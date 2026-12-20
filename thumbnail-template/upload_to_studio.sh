#!/usr/bin/env bash
# Upload ready-made thumbnails to YouTube Studio, one video at a time.
#
#   L=<cloud-browser lease id> bash upload_to_studio.sh <videoId> [<videoId> ...]
#
# Put the rendered posters in ./thumbs/<videoId>.png (1280x720, JPEG-quality PNG
# under 2 MB). This script is the fixed version: it waits for the thumbnail
# section to render before touching the file input, and it waits for
# «جارٍ التحميل» (uploading) to clear before pressing «حفظ» (save). Without those
# two waits the save reports success and the poster does not change.
#
# Proof rule: a reload of the edit page is the only proof. «تمّ حفظ» appears even
# when the upload did not take. After the save the script reloads the page and
# saves a screenshot; look at the sidebar poster in that screenshot.
one(){
 id=$1
 tools cloud_browser navigate --lease-id $L --tab-id 1 --url "https://studio.youtube.com/video/$id/edit" --json >/dev/null 2>&1
 for k in 1 2 3 4 5 6; do sleep 2; N=$(tools cloud_browser read-page --lease-id $L --tab-id 1 --json 2>/dev/null | jq -r '.content' | grep -c 'الصورة المصغّرة'); [ "$N" != "0" ] && break; done
 sleep 2
 tools cloud_browser execute-js --lease-id $L --tab-id 1 --script-file studio_thumbnail_input.js >/dev/null 2>&1; sleep 1
 REF=$(tools cloud_browser find --lease-id $L --tab-id 1 --query "تحميل ملف الصورة المصغرة" --json 2>/dev/null | jq -r '[.[]|select((.text//"")|test("تحميل ملف الصورة"))][0].ref // empty')
 if [ -z "$REF" ]; then echo "$id NO_REF"; return; fi
 tools cloud_browser upload-file --lease-id $L --tab-id 1 --file-path "thumbs/$id.png" --ref "$REF" --json >/tmp/u.json 2>/dev/null
 for k in 1 2 3 4 5 6 7; do sleep 3; N=$(tools cloud_browser read-page --lease-id $L --tab-id 1 --json 2>/dev/null | jq -r '.content' | grep -c 'جارٍ التحميل'); [ "$N" = "0" ] && break; done
 sleep 2
 SAVE=$(tools cloud_browser read-page --lease-id $L --tab-id 1 --json 2>/dev/null | jq -r '.content' | grep -m1 'button "حفظ" \[ref=' | sed -E 's/.*\[ref=(n[0-9]+)\].*/\1/')
 if [ -z "$SAVE" ]; then echo "$id NO_SAVE"; return; fi
 tools cloud_browser click --lease-id $L --tab-id 1 --ref "$SAVE" --json >/dev/null 2>&1
 sleep 6
 tools cloud_browser navigate --lease-id $L --tab-id 1 --url "https://studio.youtube.com/video/$id/edit" --json >/dev/null 2>&1
 sleep 6
 tools cloud_browser screenshot --lease-id $L --tab-id 1 --save --json 2>/dev/null | jq -r '.path' > /tmp/shot_$id.txt
 echo "$id up=$(jq -r '.uploaded' /tmp/u.json) saved=$SAVE"
}
for i in "$@"; do out=$(one "$i"); echo "$out"; case "$out" in *NO_SAVE*) echo "$i RETRY"; one "$i";; esac; done
