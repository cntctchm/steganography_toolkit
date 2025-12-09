# stego.py
from PIL import Image
import io

def _bytes_to_bits(data: bytes):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1

def _bits_to_bytes(bits):
    out = bytearray()
    b = 0
    cnt = 0
    for bit in bits:
        b = (b << 1) | bit
        cnt += 1
        if cnt == 8:
            out.append(b)
            b = 0
            cnt = 0
    return bytes(out)

def encode_message_in_image(image_bytes: bytes, message: str) -> bytes | None:
    if message is None:
        return None
    msg_bytes = message.encode('utf-8')
    msg_len = len(msg_bytes)
    if msg_len == 0:
        return None
    header = msg_len.to_bytes(4, byteorder='big')   # 4 bytes length prefix
    payload = header + msg_bytes
    payload_bits = list(_bytes_to_bits(payload))

    try:
        img = Image.open(io.BytesIO(image_bytes))
    except Exception:
        return None

    if img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGBA')

    pixels = img.load()
    width, height = img.size
    capacity = width * height * 3
    if len(payload_bits) > capacity:
        return None

    bit_iter = iter(payload_bits)
    done = False
    for y in range(height):
        for x in range(width):
            px = list(pixels[x, y])
            for c in range(3):
                try:
                    bit = next(bit_iter)
                    px[c] = (px[c] & ~1) | bit
                except StopIteration:
                    done = True
                    break
            pixels[x, y] = tuple(px)
            if done:
                break
        if done:
            break

    out = io.BytesIO()
    img.save(out, format='PNG')
    return out.getvalue()

def decode_message_from_image(image_bytes: bytes) -> str | None:
    try:
        img = Image.open(io.BytesIO(image_bytes))
    except Exception:
        return None
    if img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGBA')
    pixels = img.load()
    width, height = img.size
    bits = []
    for y in range(height):
        for x in range(width):
            px = pixels[x, y]
            for c in range(3):
                bits.append(px[c] & 1)
    if len(bits) < 32:
        return None
    header_bits = bits[:32]
    header_bytes = _bits_to_bytes(header_bits)
    msg_len = int.from_bytes(header_bytes, byteorder='big')
    total_bits_needed = 32 + msg_len * 8
    if total_bits_needed > len(bits):
        return None
    msg_bits = bits[32:32 + msg_len * 8]
    msg_bytes = _bits_to_bytes(msg_bits)
    try:
        return msg_bytes.decode('utf-8')
    except Exception:
        return None
