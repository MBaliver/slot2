export DEVKITARM=${DEVKITARM:-/opt/devkitpro/devkitARM}; export PATH=$DEVKITARM/bin:$PATH
arm-none-eabi-gcc -O2 -marm -mthumb-interwork -std=gnu99 demo.c -specs=gba.specs -o demo.elf && arm-none-eabi-objcopy -O binary demo.elf demo.gba && python3 - <<'P'
d=bytearray(open('demo.gba','rb').read()); d[0xA0:0xAC]=b'VC DEMO'.ljust(12,b'\0'); d[0xAC:0xB2]=b'\0'*6; d[0xB2]=0x96
d[0xBD]=(-(sum(d[0xA0:0xBD])+0x19))&255
d+=b'\0'*(65536-len(d)%65536); open('Sunset Sail.gba','wb').write(d); print(len(d),d[:4].hex())
P
