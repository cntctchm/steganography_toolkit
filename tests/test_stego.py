# tests/test_stego.py
from stego import encode_message_in_image, decode_message_from_image
from PIL import Image
import io

def test_encode_decode_roundtrip():
    img = Image.new('RGB', (100, 100), color=(255,255,255))
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    b = buf.getvalue()
    msg = "hello stego"
    out = encode_message_in_image(b, msg)
    assert out is not None
    got = decode_message_from_image(out)
    assert got == msg
