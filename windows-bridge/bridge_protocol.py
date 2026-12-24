import json

def encode_varint(value: int) -> bytes:
    out = bytearray()
    while value > 0x7F:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value & 0x7F)
    return bytes(out)

def encode_field(field_num: int, wire_type: int, payload: bytes) -> bytes:
    key = (field_num << 3) | wire_type
    if wire_type == 2:
        return encode_varint(key) + encode_varint(len(payload)) + payload
    elif wire_type == 0:
        return encode_varint(key) + payload
    return b""

def serialize_audio_frame(pcm_bytes: bytes, sample_rate: int = 16000, num_channels: int = 1) -> bytes:
    inner = bytearray()
    inner += encode_field(3, 2, pcm_bytes)
    inner += encode_field(4, 0, encode_varint(sample_rate))
    inner += encode_field(5, 0, encode_varint(num_channels))
    return encode_field(2, 2, bytes(inner))

def protobuf_fields(data: bytes):
    """Read the varint/length-delimited fields used by PipecatFrames."""
    offset = 0
    def varint():
        nonlocal offset
        value = 0
        for shift in range(0, 70, 7):
            if offset >= len(data):
                raise ValueError("truncated varint")
            byte = data[offset]
            offset += 1
            value |= (byte & 127) << shift
            if byte < 128:
                return value
        raise ValueError("invalid varint")
    while offset < len(data):
        key = varint()
        number, wire = key >> 3, key & 7
        if not number:
            raise ValueError("invalid field number")
        if wire == 0:
            yield number, varint()
        elif wire == 2:
            size = varint()
            end = offset + size
            if end > len(data):
                raise ValueError("truncated field")
            value = data[offset:end]
            offset = end
            yield number, value
        else:
            raise ValueError("unsupported Pipecat field")

def decode_client_frame(payload: bytes):
    """Own the native message/audio/image wire format at one boundary."""
    for number, value in protobuf_fields(payload):
        if number == 4 and isinstance(value, bytes):
            for inner_number, inner_value in protobuf_fields(value):
                if inner_number == 1 and isinstance(inner_value, bytes):
                    return {'kind': 'message', 'data': json.loads(inner_value.decode('utf-8'))}
        elif number in (2, 5, 6) and isinstance(value, bytes):
            fields = dict(protobuf_fields(value))
            content = fields.get(3)
            if not isinstance(content, bytes):
                raise ValueError('missing media data')
            if len(content) > 3 * 1024 * 1024:
                raise ValueError('media frame too large')
            if number == 2:
                rate, channels = fields.get(4, 16000), fields.get(5, 1)
                if not isinstance(rate, int) or not 8000 <= rate <= 48000 or channels not in (1, 2) or len(content) % (2 * channels):
                    raise ValueError('invalid PCM frame')
                return {'kind': 'audio', 'pcm': content, 'sample_rate': rate, 'channels': channels}
            mime = fields.get(4, b'image/jpeg')
            if not isinstance(mime, bytes) or mime.decode('utf-8') not in ('image/jpeg', 'image/png', 'image/webp'):
                raise ValueError('unsupported image format')
            return {'kind': 'image', 'source': 'camera' if number == 6 else 'screen', 'data': content, 'mime': mime.decode('utf-8')}
    return None

def submitted_text(data):
    if not isinstance(data, dict):
        return None
    body = data.get("data")
    if not isinstance(body, dict):
        return None
    if data.get("type") == "send-text":
        text = body.get("content")
    elif data.get("type") in ("text.submit", "text-input"):
        text = body.get("text")
    else:
        return None
    if isinstance(text, str) and len(text) > 8000:
        raise ValueError('text too long')
    return text if isinstance(text, str) and text.strip() else None

