// Port of injector/slot2app/cgfx.py: the 3D banner that ships with mGBA (CGFX, MPL-2.0).
const VERTEX = 20;

// Linear index, top row first, of every pixel in the order the GPU stores them.
function swizzle(w, h) {
  const out = new Uint32Array(w * h);
  let n = 0;
  for (let ty = 0; ty < h; ty += 8) for (let tx = 0; tx < w; tx += 8) for (let i = 0; i < 64; i++) {
    const x = (i & 1) | (i >> 1 & 2) | (i >> 2 & 4), y = (i >> 1 & 1) | (i >> 2 & 2) | (i >> 3 & 4);
    out[n++] = (ty + y) * w + tx + x;
  }
  return out;
}

export class Cgfx {
  // shapes: {material: {vertices: [[x, y, z, u, v]], indices}}; textures: {name: {w, h, rgb}}
  constructor(bytes) {
    this.data = bytes.slice();
    this.view = new DataView(this.data.buffer);
    const model = this.#entries(0)[0][1], base = model + 0xB4;
    const materials = this.#dict(this.#rel(base + 12)).map(([name]) => name);
    this.textureAt = Object.fromEntries(this.#entries(1));
    this.textures = {};
    for (const [name, at] of Object.entries(this.textureAt)) this.textures[name] = this.#readTexture(at);
    this.shapes = {};
    this.shapeAt = {};
    for (let i = 0; i < this.#u32(base); i++) {
      const mesh = this.#rel(this.#rel(base + 4) + 4 * i), name = materials[this.#u32(mesh + 0x1C)];
      this.shapeAt[name] = this.#rel(this.#rel(base + 20) + 4 * this.#u32(mesh + 0x18));
      this.shapes[name] = this.#readShape(this.shapeAt[name]);
    }
  }

  #u32(at) { return this.view.getUint32(at, true); }
  #rel(at) { const offset = this.view.getInt32(at, true); return offset ? at + offset : 0; }
  #name(at) { let text = ''; while (this.data[at]) text += String.fromCharCode(this.data[at++]); return text; }
  #dict(at) {
    return Array.from({ length: this.#u32(at + 8) }, (_, i) =>
      [this.#name(this.#rel(at + 0x1C + i * 16 + 8)), this.#rel(at + 0x1C + i * 16 + 12)]);
  }
  #entries(kind) { return this.#dict(this.#rel(0x14 + 8 + kind * 8 + 4)); }
  #indexStream(shape) {
    const set = this.#rel(this.#rel(shape + 0x30)), primitive = this.#rel(this.#rel(set + 0x10));
    return this.#rel(this.#rel(primitive + 4));
  }
  #vertexStream(shape) { return this.#rel(this.#rel(shape + 0x3C)); }

  #readShape(at) {
    const stream = this.#indexStream(at), buffer = this.#vertexStream(at), wide = this.#u32(stream) === 0x1403;
    const start = this.#rel(stream + 0xC), count = this.#u32(stream + 8) / (wide ? 2 : 1);
    const indices = Array.from({ length: count }, (_, i) => wide ? this.view.getUint16(start + i * 2, true) : this.data[start + i]);
    const first = this.#rel(buffer + 0x18), size = this.#u32(buffer + 0x14);
    const vertices = Array.from({ length: Math.floor(size / VERTEX) }, (_, i) =>
      Array.from({ length: 5 }, (_, k) => this.view.getFloat32(first + i * VERTEX + k * 4, true)));
    return { vertices, indices };
  }

  #readTexture(at) {
    const h = this.#u32(at + 0x18), w = this.#u32(at + 0x1C), start = this.#rel(at + 0x48), rgb = new Uint8Array(w * h * 3);
    if (this.#u32(at + 0x34) !== 1) throw new Error('Unexpected texture format in the 3D model');
    swizzle(w, h).forEach((target, i) => {
      for (let k = 0; k < 3; k++) rgb[target * 3 + k] = this.data[start + i * 3 + 2 - k];
    });
    return { w, h, rgb };
  }

  save() {
    let image = 0;
    while (String.fromCharCode(...this.data.subarray(image, image + 4)) !== 'IMAG') image++;
    const out = new Uint8Array(0x100000), view = new DataView(out.buffer);
    out.set(this.data.subarray(0, image + 8));
    this.view = view;
    let end = image + 8;
    const place = (size, align) => { end += (align - end % align) % align; const at = end; end += size; return at; };
    const put = (at, value) => view.setInt32(at, value, true);
    for (const [name, { vertices, indices }] of Object.entries(this.shapes)) {
      const shape = this.shapeAt[name], stream = this.#indexStream(shape), buffer = this.#vertexStream(shape);
      const wide = vertices.length > 256, size = indices.length * (wide ? 2 : 1);
      put(stream, wide ? 0x1403 : 0x1401);
      put(stream + 8, size);
      let at = place(size, 0x10);
      put(stream + 0xC, at - (stream + 0xC));
      indices.forEach((value, i) => wide ? view.setUint16(at + i * 2, value, true) : view.setUint8(at + i, value));
      put(buffer + 0x14, vertices.length * VERTEX);
      at = place(vertices.length * VERTEX, 0x80);
      put(buffer + 0x18, at - (buffer + 0x18));
      vertices.forEach((v, i) => v.forEach((value, k) => view.setFloat32(at + i * VERTEX + k * 4, value, true)));
      const box = this.#rel(shape + 0x1C) + 4;
      for (let k = 0; k < 3; k++) {
        let low = Infinity, high = -Infinity;
        for (const v of vertices) { low = Math.min(low, v[k]); high = Math.max(high, v[k]); }
        view.setFloat32(box + k * 4, (low + high) / 2, true);
        view.setFloat32(box + 48 + k * 4, high - low, true);
      }
    }
    for (const [name, { w, h, rgb }] of Object.entries(this.textures)) {
      const at = this.textureAt[name], data = place(w * h * 2, 0x80);
      for (const [field, value] of [[0x18, h], [0x1C, w], [0x24, 0x8363], [0x34, 3], [0x3C, h], [0x40, w],
        [0x44, w * h * 2], [0x50, 16]]) put(at + field, value);
      put(at + 0x48, data - (at + 0x48));
      swizzle(w, h).forEach((source, i) => view.setUint16(data + i * 2,
        rgb[source * 3] >> 3 << 11 | rgb[source * 3 + 1] >> 2 << 5 | rgb[source * 3 + 2] >> 3, true));
    }
    put(image + 4, end - image);
    put(0xC, end);
    return out.slice(0, end);
  }
}
