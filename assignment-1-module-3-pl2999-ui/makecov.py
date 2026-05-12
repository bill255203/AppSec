import struct

def card_bytes(records, merchant=b"COV", customer=b"X"*32):
    data = merchant.ljust(32, b" ")
    data += customer.ljust(32, b" ")[:32]
    data += struct.pack("<I", len(records))

    for rtype, payload in records:
        rec = struct.pack("<I", 8 + len(payload))
        rec += struct.pack("<I", rtype)
        rec += payload
        data += rec

    return struct.pack("<I", len(data) + 4) + data

def make_cov1(path):
    # animated message record (type 3)
    msg = b"COV1_PUTS".ljust(32, b"A")

    prog = bytearray(256)
    # opcode 0x07 => puts(msg)
    prog[0:3] = bytes([0x07, 0x00, 0x00])
    # then stop
    prog[3:6] = bytes([0x08, 0x00, 0x00])

    payload = msg + bytes(prog)
    blob = card_bytes([(3, payload)], merchant=b"COV1", customer=b"Y"*32)

    with open(path, "wb") as f:
        f.write(blob)

def make_cov2(path):
    msg = b"COV2_LOOP".ljust(32, b"B")

    prog = bytearray(256)
    # opcode 0x00 => do nothing, but will fall through to pc+=3/usleep/steps++
    prog[0:3] = bytes([0x00, 0x00, 0x00])
    # then stop
    prog[3:6] = bytes([0x08, 0x00, 0x00])

    payload = msg + bytes(prog)
    blob = card_bytes([(3, payload)], merchant=b"COV2", customer=b"Z"*32)

    with open(path, "wb") as f:
        f.write(blob)

if __name__ == "__main__":
    make_cov1("testcases/valid/cov1.gft")
    make_cov2("testcases/valid/cov2.gft")
    print("Wrote testcases/valid/cov1.gft and cov2.gft")
