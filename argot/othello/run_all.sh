sha256sum -c MANIFEST_R11.sha256 && python3 r11.py 9000 r11.json > r11.log 2>&1
python3 r11.py 9000 r11_untrained.json untrained > r11_untrained.log 2>&1
python3 r11.py 9000 r11_championship.json championship > r11_championship.log 2>&1
