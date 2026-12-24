"""Import the owner's local API settings into the verified, connected Ani trial."""
import argparse

import json
from pathlib import Path
import re
import socket
import struct
import subprocess
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent
PACKAGE = "inc.animation.animate.selfuse.anitrial"

def provision(serial):
    build = json.loads((ROOT / "build/latest.json").read_text("utf8"))
    if build["package"] != PACKAGE or build["debuggable"]:
        raise RuntimeError("Expected signed Ani trial release")
    def adb(*args):
        result = subprocess.run([str(WORK / "android_toolchain/sdk/platform-tools/adb.exe"), "-s", serial, *map(str, args)], capture_output=True, timeout=100, check=True)
        return result.stdout
    path = adb("shell", "pm", "path", PACKAGE).decode().strip().removeprefix("package:")
    if not re.fullmatch(r"/data/app/[A-Za-z0-9./=~_+-]+/base.apk", path):
        raise RuntimeError("Install the matching Ani release first")
    if adb("shell", "sha256sum", path).decode().split()[0] != build["sha256"]:
        raise RuntimeError("Installed APK differs from signed trial build")
    def nodes():
        tmp = "/data/local/tmp/ani-ui-" + str(time.monotonic_ns()) + ".xml"
        try:
            adb("shell", "uiautomator", "dump", tmp)
            return list(ET.fromstring(adb("exec-out", "cat", tmp)).iter("node"))
        finally:
            adb("shell", "rm", "-f", tmp)
    def bounds(node):
        return list(map(int, re.findall(r"-?\d+", node.attrib["bounds"])))
    def press(label):
        for i in range(7):
            ui = nodes()
            for n in ui:
                if n.get("text") == label or n.get("content-desc") == label:
                    x,y,r,b = bounds(n)
                    if r>x and b>y:
                        adb("shell","input","tap",(x+r)//2,(y+b)//2)
                        return
            if ui and i < 6:
                x,y,r,b = bounds(ui[0])
                adb("shell","input","swipe",(x+r)//2,y+(b-y)*4//5,(x+r)//2,y+(b-y)//3,370)
        raise RuntimeError("Settings control unavailable: "+label)
    adb("shell","am","start","-W","-f","0x10008000","-n",build["component"],"--es","screen","settings")
    press("聊天模型 API")
    press("chat-import-computer")
    cfg=json.loads((WORK / "bridge_config.json").read_text("utf-8-sig"))
    voice_key=cfg["tts_api_key"]
    stt_key=cfg.get("stt_api_key") or voice_key
    data={"chat":{"base":cfg["llm_api_base"],"model":cfg["llm_model"],"key":cfg["llm_api_key"],"protocol":"deepseek","mode":"off","stream":True},"ttsKey":voice_key,"sttKey":stt_key}
    payload=json.dumps(data,ensure_ascii=False).encode()
    port=int(adb("forward","tcp:0","localabstract:"+PACKAGE+".setup"))
    try:
        with socket.create_connection(("127.0.0.1",port),8) as s:
            s.settimeout(25)
            s.sendall(struct.pack(">I",len(payload))+payload)
            if s.recv(1)!=bytes([1]):
                raise RuntimeError("Device did not confirm encrypted readback")
    finally:
        adb("forward","--remove","tcp:"+str(port))
    adb("shell","am","start","-W","-f","0x10008000","-n",build["component"])
    return {"package":PACKAGE,"apk_sha256":build["sha256"],"model":cfg["llm_model"],"chat_tts_stt_encrypted_readback":True}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial",required=True)
    args=parser.parse_args()
    print(json.dumps(provision(args.serial),ensure_ascii=False))
