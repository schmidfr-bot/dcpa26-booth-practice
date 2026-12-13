#!/bin/bash
cd /home/claude/var
A="{\"base\":\"out/snow_rig.glb\",\"suit\":\"/home/claude/assets/suits01/clothes/toigo_male_suit_tie_and_jacket/jacket_tie_pants.obj\",\"tex\":\"/home/claude/var/cast/m1_suit.jpg\",\"out\":\"out/snow_rig_suit.glb\",\"kz\":0.97,\"dz\":0.05,\"arm_deg\":40,\"shoulder_x\":0.19,\"loose\":1.06,\"nowrap\":true,\"drop_shirt\":true,\"body_cut\":0.046,\"zcut\":0.80${1:+,$1}}"
/home/claude/bl/bin/python fit_suit.py "$A" 2>&1 | grep -E "sleeve|SUIT OK|rror|Trace"
H=/home/claude/assets/hair01/hair; /home/claude/bl/bin/python fit_hair.py "{\"base\":\"out/snow_rig_suit.glb\",\"hair\":\"$H/culturalibre_hair_02/mhair02.obj\",\"tex\":\"/home/claude/var/cast/m1_hairtex.png\",\"out\":\"out/snow_rig_m1.glb\",\"sx\":1.25,\"sy\":1.1,\"sz\":1.0,\"dz\":0.0}" 2>&1 | grep -E "HAIR OK|rror|Trace"
cd /home/claude/tools && npx gltf-transform meshopt /home/claude/var/out/snow_rig_m1.glb /home/claude/vt/chars/snow_rig_m1.glb --level medium >/dev/null 2>&1
