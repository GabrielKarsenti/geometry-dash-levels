import base64
import gzip
import os
import re
from pathlib import Path

from Crypto.Cipher import AES

gd = Path(os.environ["GD"])
levels = gd / "CCLocalLevels.dat"
cipher = AES.new(
    bytes.fromhex("69707539545576353479765d6973464d6835403b742e3577333445325279407b"),
    AES.MODE_ECB,
)


def decode(data):
    xml = cipher.decrypt(data)
    if 0 < xml[-1] <= 16 and xml.endswith(bytes([xml[-1]]) * xml[-1]):
        xml = xml[: -xml[-1]]
    return xml


def encode(xml):
    n = 16 - len(xml) % 16
    return cipher.encrypt(xml + bytes([n]) * n)


def unpack(s):
    return gzip.decompress(base64.urlsafe_b64decode(s + b"===")).decode()


if __name__ == "__main__":
    xml = decode(levels.read_bytes())
    print(xml[:290], xml[-340:], len(xml), encode(xml) == levels.read_bytes())
    print(len(re.findall(b"<k>k_\\d+</k>", xml)))
    for part in re.split(rb"<k>k_\d+</k>", xml)[1:3]:
        print(re.sub(b"<s>.{85,}?</s>", b"<s>...</s>", part)[:1200])
