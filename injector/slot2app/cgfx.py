"""Reads and rewrites the 3D banner that ships with mGBA (CGFX, MPL-2.0).

Only what that file needs: unlit meshes with position and texture coordinates,
one index stream each, and uncompressed textures. The metadata is kept as it
is; vertices, indices and textures are written again after it.
"""
import struct

VERTEX = 20  # position (3 floats) and texture coordinates (2 floats)
RGB8, RGB565 = 1, 3  # hardware formats
GL_TYPE = {RGB8: 0x1401, RGB565: 0x8363}
BYTES = {RGB8: 3, RGB565: 2}


def swizzle(w, h):
    """Linear index, top row first, of every pixel in the order the GPU stores them."""
    tile = [((i & 1) | (i >> 1 & 2) | (i >> 2 & 4), (i >> 1 & 1) | (i >> 2 & 2) | (i >> 3 & 4)) for i in range(64)]
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            for x, y in tile:
                yield (ty + y) * w + tx + x


class Cgfx:
    """shapes: {material: (vertices, indices)}; textures: {name: (w, h, rgb bytes)}.
    Each material here has a texture of the same name."""

    def __init__(self, data):
        self.data = bytearray(data)
        if data[:4] != b"CGFX":
            raise ValueError("not a CGFX file")
        model = self._entries(0)[0][1]
        base = model + 0xB4
        materials = [name for name, _ in self._dict(self._rel(base + 12))]
        self.texture_at = dict(self._entries(1))
        self.textures = {name: self._read_texture(at) for name, at in self.texture_at.items()}
        self.shapes, self.shape_at = {}, {}
        for i in range(self._u32(base)):
            mesh = self._rel(self._rel(base + 4) + 4 * i)
            name = materials[self._u32(mesh + 0x1C)]
            self.shape_at[name] = self._rel(self._rel(base + 20) + 4 * self._u32(mesh + 0x18))
            self.shapes[name] = self._read_shape(self.shape_at[name])

    def _u32(self, at):
        return struct.unpack_from("<I", self.data, at)[0]

    def _put(self, at, value):
        struct.pack_into("<I", self.data, at, value)

    def _rel(self, at):
        return at + self._u32(at) if self._u32(at) else 0

    def _name(self, at):
        return self.data[at:self.data.index(b"\0", at)].decode()

    def _dict(self, at):
        return [(self._name(self._rel(at + 0x1C + i * 16 + 8)), self._rel(at + 0x1C + i * 16 + 12))
                for i in range(self._u32(at + 8))]

    def _entries(self, kind):
        return self._dict(self._rel(0x14 + 8 + kind * 8 + 4))

    def _index_stream(self, shape):
        primitive_set = self._rel(self._rel(shape + 0x30))
        primitive = self._rel(self._rel(primitive_set + 0x10))
        return self._rel(self._rel(primitive + 4))

    def _vertex_stream(self, shape):
        return self._rel(self._rel(shape + 0x3C))

    def _read_shape(self, at):
        stream, vertices = self._index_stream(at), self._vertex_stream(at)
        wide = self._u32(stream) == 0x1403
        size, start = self._u32(stream + 8), self._rel(stream + 0xC)
        indices = list(struct.unpack_from(f"<{size // (2 if wide else 1)}{'H' if wide else 'B'}", self.data, start))
        size, start = self._u32(vertices + 0x14), self._rel(vertices + 0x18)
        return [struct.unpack_from("<5f", self.data, start + i)
                for i in range(0, size - VERTEX + 1, VERTEX)], indices

    def _read_texture(self, at):
        h, w, start = self._u32(at + 0x18), self._u32(at + 0x1C), self._rel(at + 0x48)
        if self._u32(at + 0x34) != RGB8:
            raise ValueError("unexpected texture format")
        pixels = bytearray(w * h * 3)
        for i, target in enumerate(swizzle(w, h)):
            pixels[target * 3:target * 3 + 3] = self.data[start + i * 3:start + i * 3 + 3][::-1]
        return w, h, bytes(pixels)

    def _set_bounds(self, shape, vertices):
        box = self._rel(shape + 0x1C) + 4
        low = [min(v[k] for v in vertices) for k in range(3)]
        high = [max(v[k] for v in vertices) for k in range(3)]
        struct.pack_into("<3f", self.data, box, *[(a + b) / 2 for a, b in zip(low, high)])
        struct.pack_into("<3f", self.data, box + 48, *[b - a for a, b in zip(low, high)])

    def save(self):
        start = self.data.index(b"IMAG")
        del self.data[start + 8:]
        out = self.data

        def place(data, align):
            out.extend(b"\0" * (-len(out) % align))
            at = len(out)
            out.extend(data)
            return at

        for name, (vertices, indices) in self.shapes.items():
            shape = self.shape_at[name]
            stream, buffer = self._index_stream(shape), self._vertex_stream(shape)
            wide = len(vertices) > 256
            raw = struct.pack(f"<{len(indices)}{'H' if wide else 'B'}", *indices)
            self._put(stream, 0x1403 if wide else 0x1401)
            self._put(stream + 8, len(raw))
            self._put(stream + 0xC, place(raw, 0x10) - (stream + 0xC))
            raw = b"".join(struct.pack("<5f", *v) for v in vertices)
            self._put(buffer + 0x14, len(raw))
            self._put(buffer + 0x18, place(raw, 0x80) - (buffer + 0x18))
            self._set_bounds(shape, vertices)
        for name, (w, h, pixels) in self.textures.items():
            at = self.texture_at[name]
            raw = bytearray()
            for i in swizzle(w, h):
                r, g, b = pixels[i * 3:i * 3 + 3]
                raw += struct.pack("<H", r >> 3 << 11 | g >> 2 << 5 | b >> 3)
            for field, value in ((0x18, h), (0x1C, w), (0x24, GL_TYPE[RGB565]), (0x34, RGB565), (0x3C, h),
                                 (0x40, w), (0x44, len(raw)), (0x50, 16)):
                self._put(at + field, value)
            self._put(at + 0x48, place(raw, 0x80) - (at + 0x48))
        self._put(start + 4, len(out) - start)
        self._put(0xC, len(out))
        return bytes(out)
