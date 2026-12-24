"""Measure bubble and sticker coordinates in real emulator screenshots."""
from collections import deque
import json
import math
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageDraw
from xml.etree import ElementTree
import re

from measure_diary_portrait_geometry import fit, marks

OUT = Path(sys.argv[1])
BASE = OUT.parent / "ui-697465-diary-20261125-102357"
DPI = {"landscape": 240, "portrait": 390, "narrow": 360}
meta = json.loads((OUT / "results.json").read_text(encoding="utf-8"))
orientations = set()
measurements = {}

def geometry(orientation):
    dpi = DPI[orientation]
    scale = round(220 * (dpi / 160) / .96)
    scales = range(310, 565, 7) if orientation == "narrow" else range(scale - 52, scale + 55, 7)
    return fit(OUT / (orientation + "-empty.png"),
               (scales, range(-85, 88, 4), range(0, 222, 5)))


def largest_white_component(image, bounds):
    width, height = image.size
    x1, y1, x2, y2 = bounds
    search = (max(0, x1 - 85), max(0, y1 - 72), min(width, x2 + 85), min(height, y2 + 62))
    region = image.convert("RGB").crop(search)
    w, h = region.size
    remaining = {(i % w, i // w) for i, rgb in enumerate(region.get_flattened_data()) if min(rgb) >= 238}
    largest = []
    while remaining:
        origin = remaining.pop()
        queue = deque((origin,))
        points = [origin]
        while queue:
            x, y = queue.popleft()
            for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if point in remaining:
                    remaining.remove(point)
                    queue.append(point)
                    points.append(point)
        if len(points) > len(largest):
            largest = points
    if not largest:
        return None, set()
    points = {(x+search[0],y+search[1]) for x,y in largest}
    return (min(x for x,y in points), min(y for x,y in points),
            1+max(x for x,y in points), 1+max(y for x,y in points)), points


def overlay_color(image, empty, bbox, predicate):
    data = image.crop(bbox).convert("RGB")
    diff = ImageChops.difference(data, empty.crop(bbox).convert("RGB"))
    width, height = data.size
    pixels = [(i % width + bbox[0], i // width + bbox[1]) for i, (current, change) in enumerate(zip(
        data.get_flattened_data(), diff.get_flattened_data())) if max(change) >= 25 and predicate(*current)]
    if not pixels:
        return None, 0, []
    return (min(p[0] for p in pixels), min(p[1] for p in pixels),
            max(p[0] for p in pixels)+1, max(p[1] for p in pixels)+1), len(pixels), pixels


def blush_cheeks(pixels, empty, split_x):
    """Classify the uncovered surface at each red pixel from the matched empty capture."""
    regions = {side: {"skin_pixels": 0, "dark_hair_pixels": 0, "edge_or_other_pixels": 0}
               for side in ("image_left", "image_right")}
    category_points = []
    for x, y in pixels:
        r, g, b = empty.getpixel((x, y))
        # Warm face fill versus the near-black violet hair shadow in this artwork.
        # Preserve intermediate and ambiguous boundary colors as a separate count.
        if r >= 165 and r - g >= 18 and g - b >= 12:
            kind = "skin_pixels"
        elif r <= 85 and g <= 60 and b >= r + 5 and b >= g + 9:
            kind = "dark_hair_pixels"
        else:
            kind = "edge_or_other_pixels"
        regions["image_left" if x < split_x else "image_right"][kind] += 1
        category_points.append(((x, y), kind))
    return regions, category_points


def compare_pair(new, old, name):
    if not new.is_file() or not old.is_file():
        return
    before, after = [Image.open(file).convert("RGB") for file in (old,new)]
    target_h = min(950, before.height, after.height)
    before = before.resize((round(before.width*target_h/before.height),target_h))
    after = after.resize((round(after.width*target_h/after.height),target_h))
    canvas = Image.new("RGB",(before.width+after.width, target_h+28),"#17131d")
    canvas.paste(before,(0,28));canvas.paste(after,(before.width,28))
    draw=ImageDraw.Draw(canvas)
    draw.text((12,8),"697465",fill="white")
    draw.text((before.width+12,8),"697466",fill="white")
    canvas.save(OUT/name)


for orientation, dpi in DPI.items():
    if not (OUT / (orientation + "-empty.png")).exists():
        continue
    orientations.add(orientation)
    empty, (error, scale, dx, dy) = geometry(orientation)
    coord = lambda mark: (round(marks[mark][0] * scale + dx), round(marks[mark][1] * scale + dy))
    left_eye=coord("image_left_iris"); right_eye=coord("image_right_iris")
    mouth_edges=[coord("mouth_left"),coord("mouth_right")]
    centers=[coord("left_cheek"),coord("right_cheek")]
    radius=round(8*dpi/160)
    irises=set()
    iris_dx,iris_dy=6*dpi/160,5.2*dpi/160
    for eye_x,eye_y in (left_eye,right_eye):
        for y in range(round(eye_y-iris_dy),round(eye_y+iris_dy)+1):
            for x in range(round(eye_x-iris_dx),round(eye_x+iris_dx)+1):
                r,g,b=empty.getpixel((x,y))
                if ((x-eye_x)/iris_dx)**2+((y-eye_y)/iris_dy)**2<1 and b>90 and b>r+22 and b>g+8:
                    irises.add((x,y))
    face=Image.new("1",empty.size)
    face_polygon=[(470,365),(585,365),(650,430),(703,450),(699,503),(658,555),
                  (600,590),(563,614),(508,590),(467,550),(455,487),(457,428)]
    ImageDraw.Draw(face).polygon([(round(x*scale+dx),round(y*scale+dy)) for x,y in face_polygon],fill=1)
    mouth=Image.new("1",empty.size)
    mouth_path=[(548,513),(565,527),(582,535),(598,547),(612,551)]
    ImageDraw.Draw(mouth).line([(round(x*scale+dx),round(y*scale+dy)) for x,y in mouth_path],
                              fill=1,width=round(2*dpi/160))
    protected = list(zip(("left_eye","right_eye","mouth_left","mouth_right"),[left_eye,right_eye,*mouth_edges]))
    measurements[orientation] = {
        "dimensions": empty.size, "landmarks": {name:coord(name) for name in marks},
        "mean_asset_fit_error": round(error,2), "bubbles":{}, "stickers":{}
    }
    target = measurements[orientation]
    for tag, info in meta["titles"].items():
        if not tag.startswith(orientation + "-"):
            continue
        img=Image.open(OUT/(tag+".png")).convert("RGB")
        bounds, pixels=largest_white_component(img, info["text_bounds"])
        if bounds is None:
            target["bubbles"][tag]={"white_capsule_located":False}
            continue
        overlaps=[]
        for name,(x,y) in protected:
            if any((xx,yy) in pixels for xx in range(x-radius,x+radius+1)
                   for yy in range(y-radius,y+radius+1) if (x-xx)**2+(y-yy)**2<=radius**2):
                overlaps.append(name)
        target["bubbles"][tag] = {
            "capsule_bbox":bounds,"facial_landmark_overlap":overlaps,
            "gutter_right_dp":round((img.width-bounds[2])*160/dpi,1),
            "horizontal_gap_from_far_eye_dp":round((bounds[0]-right_eye[0])*160/dpi,1),
            "text_height_dp":round((info["text_bounds"][3]-info["text_bounds"][1])*160/dpi,1),
            "attribution_bbox":info["attribution_bounds"],
            "attribution_height_dp":round((info["attribution_bounds"][3]-info["attribution_bounds"][1])*160/dpi,1)
        }
    top=(0, max(44,round(dy+20)), min(empty.width,round(max(right_eye[0],*map(lambda xy:xy[0],centers))+180*dpi/390)), min(empty.height,mouth_edges[1][1] + round(85*dpi/390)))
    for kind, predicate in {
        "wow":lambda r,g,b:r>=200 and g>=160 and b<105,
        "love":lambda r,g,b:r>=200 and g<105 and b>=110,
        "rage":lambda r,g,b:r>=190 and g<95 and b<95,
        "shy":lambda r,g,b:r>=188 and g<91 and b<105,
        "cry":lambda r,g,b:r<105 and 110<=g<=195 and b>195,
    }.items():
        suffix={"wow":"wow-short","shy":"shy-long"}.get(kind,kind) if orientation=="narrow" else kind
        frame=OUT / (orientation + "-" + suffix + ".png")
        sources = [frame] + sorted(OUT.glob(orientation + "-" + suffix + "-frame-*.png"))
        entries=[]
        blush_points = {}
        for candidate in sources:
            if candidate.exists():
                box,count,pixels=overlay_color(Image.open(candidate),empty,top,predicate)
                sample={"file":candidate.name,"bbox":box,"changed_pixels":count}
                if pixels and kind in {"shy","cry"}:
                    sample["blue_iris_covered_pixels"]=len(irises.intersection(pixels))
                    sample["mouth_outline_covered_pixels"]=sum(mouth.getpixel(p) for p in pixels)
                    sample["distance_to_right_pupil_px"]=round(min(math.dist(right_eye,p) for p in pixels),2)
                    if kind=="cry":
                        sample["outside_face_outline_pixels"]=sum(not face.getpixel(p) for p in pixels)
                    if kind=="shy":
                        sample["cheeks"], blush_points[candidate.name] = blush_cheeks(
                            pixels, empty, sum(center[0] for center in centers) / 2)
                entries.append(sample)
        if entries:
            report = max(entries,key=lambda entry:entry["changed_pixels"]).copy()
            visible=[sample for sample in entries if sample["changed_pixels"]>0]
            report["visible_frame_count"] = len(visible)
            report["sample_count"] = len(entries)
            if visible and kind in {"shy","cry"}:
                report["nearest_pupil_frame"]=min(visible,key=lambda frame:frame["distance_to_right_pupil_px"])
                report["max_iris_overlap_across_frames"]=max(frame["blue_iris_covered_pixels"] for frame in visible)
                report["max_mouth_overlap_across_frames"]=max(frame["mouth_outline_covered_pixels"] for frame in visible)
            if visible and kind == "shy":
                report["cheek_samples"] = [{"file": item["file"], **item["cheeks"]} for item in visible]
                for side in ("image_left", "image_right"):
                    worst = max(visible, key=lambda item: item["cheeks"][side]["dark_hair_pixels"])
                    report["worst_" + side + "_hair_frame"] = {"file": worst["file"], **worst["cheeks"][side]}
                worst = report["worst_image_right_hair_frame"]["file"]
                sample = Image.open(OUT / worst).convert("RGB")
                overlay = empty.copy()
                colors = {"skin_pixels": "#00f283", "dark_hair_pixels": "#00cfff",
                          "edge_or_other_pixels": "#ffff21"}
                for point, category in blush_points[worst]:
                    overlay.putpixel(point, tuple(bytes.fromhex(colors[category][1:])))
                points = [point for point, _ in blush_points[worst]]
                x_values, y_values = zip(*points)
                bounds = (min(x_values)-12, min(y_values)-12, max(x_values)+13, max(y_values)+13)
                width, height = bounds[2] - bounds[0], bounds[3] - bounds[1]
                canvas = Image.new("RGB", (width * 6, height * 3 + 22), "#17131d")
                for i, img in enumerate((sample, overlay)):
                    canvas.paste(img.crop(bounds).resize((width * 3, height * 3), Image.Resampling.NEAREST),
                                 (i * width * 3, 22))
                draw = ImageDraw.Draw(canvas)
                draw.text((6, 6), "Capture", fill="white")
                draw.text((width * 3 + 6, 6), "Skin / Shadow / Other", fill="white")
                canvas.save(OUT / (orientation + "-shy-cheek-surfaces.png"))
            target["stickers"][kind] = report
    measured_short=target["bubbles"].get(orientation + ("-wow-short" if orientation=="narrow" else "-short"),{})
    measured_long=target["bubbles"].get(orientation + ("-shy-long" if orientation=="narrow" else "-long"),{})
    if "text_height_dp" in measured_short and "text_height_dp" in measured_long:
        target["long_to_short_text_height_ratio"]=round(measured_long["text_height_dp"]/measured_short["text_height_dp"],2)

baseline = json.loads((OUT.parent/"ui-697466-baseline-geometry"/"landmarks.json").read_text(encoding="utf8"))
for mode, previous in (("landscape","header"),("portrait","portrait")):
    if mode not in measurements:
        continue
    before_eye=baseline["fits"][mode]["landmarks"]["image_right_iris"]["pixels"][0]
    for mood in ("shy","wow"):
        old = BASE / f"{mood}-{previous}.png"
        observed=measurements[mode]["stickers"].get(mood,{})
        active=observed.get("file") if observed.get("changed_pixels",0)>0 else None
        compare_pair(OUT/(active or f"{mode}-{mood}.png"), old, f"compare-{mode}-{mood}.png")
        previous_xml=old.with_suffix(".xml")
        if not previous_xml.is_file() or f"{mode}-{mood}" not in meta["titles"]:
            continue
        prefix=meta["titles"][f"{mode}-{mood}"]["text"][:9]
        old_nodes=[node for node in ElementTree.parse(previous_xml).iter("node")
                   if node.get("text","").strip().startswith(prefix)]
        if not old_nodes:
            continue
        old_bounds=tuple(map(int,re.findall(r"\d+",old_nodes[0].get("bounds",""))))
        if len(old_bounds)==4:
            old_cap,_=largest_white_component(Image.open(old),old_bounds)
            if old_cap:
                measurements[mode]["bubbles"][f"{mode}-{mood}"]["before_697465_gap_from_far_eye_dp"] = round(
                    (old_cap[0]-before_eye)*160/DPI[mode],1)

(OUT/"geometry.json").write_text(json.dumps(measurements,ensure_ascii=False,indent=2),encoding="utf-8")
print(OUT/"geometry.json")
