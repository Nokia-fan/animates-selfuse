"""Adjust only the original diary thought on tablet-size windows."""
from pathlib import Path

HELPER = "Llocal/animates/originalui/TabletDiaryThought;"

def patch_tablet_thought(source_root: Path, patch_root: Path):
    relative = Path("cr/m0.smali")
    source = (source_root / relative).read_text(encoding="utf8")
    def before(anchor, code):
        nonlocal source
        assert source.count(anchor) == 1, anchor
        source = source.replace(anchor, code + "\n\n" + anchor)
    before("    shr-int/lit8 v7, v16, 0x9\n\n    and-int/lit8 v7, v7, 0xe\n\n    or-int/lit8 v7, v7, 0x40",
           f"""    invoke-static {{v5, v4, v11}}, {HELPER}->position(Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v5
    check-cast v5, Ln3/q;""")
    before("    invoke-static {v6, v13}, Lr3/h;->d(Ln3/q;Loy/c;)Ln3/q;",
           f"""    invoke-static {{v13, v0}}, {HELPER}->tail(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v13
    check-cast v13, Loy/c;""")
    anchor = "    move/from16 v0, v26\n\n    invoke-static/range {v3 .. v23}, Lu2/s2;->b"
    assert source.count(anchor) == 1
    source=source.replace(anchor, f"""    move/from16 v0, v26
    invoke-static/range {{v20 .. v20}}, {HELPER}->wide(Ljava/lang/Object;)Z
    move-result v16
    if-eqz v16, :original_thought_lines
    const/4 v15, 0x2
    const/16 v17, 0x2
    const v23, 0x1affa
    :original_thought_lines
    const/16 v16, 0x0

    invoke-static/range {{v3 .. v23}}, Lu2/s2;->b""")
    # Place both the portrait and its native sticker frame in the same tablet crop.
    for register, field, composer, method, suffix in (
        ("v4","f","v11","portraitInset","add-float/2addr v3, v4"),
        ("v4","e","v11","portraitSize","invoke-static {v3, v4}"),
        ("v4","f","v13","portraitInset","sget v5, Lcr/m0;->g:F"),
        ("v5","e","v13","portraitSize","invoke-static {v4, v5}"),
    ):
        load=f"    sget {register}, Lcr/m0;->{field}:F"
        anchor=load+"\n\n    "+suffix
        assert source.count(anchor)==1, anchor
        source=source.replace(anchor,load+f"\n    invoke-static {{{register}, {composer}}}, {HELPER}->{method}(FLjava/lang/Object;)F\n    move-result {register}\n\n    "+suffix)
    anchor="    :goto_245\n    if-eqz v6, :cond_262"
    assert source.count(anchor)==1
    source=source.replace(anchor,"    :goto_245\n"+f"    invoke-static {{v4, v11}}, {HELPER}->wordmark(Ljava/lang/Object;Ljava/lang/Object;)V\n"+ "    if-eqz v6, :cond_262")
    target=patch_root/relative
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(source,encoding="utf8")
