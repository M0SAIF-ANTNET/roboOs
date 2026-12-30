import re
p = "overlay/usr/share/slate/settings/main.py"
s = open(p, encoding="utf-8").read()
s = s.replace('"CPU &amp; Memory"', '"CPU & Memory"')
s = re.sub(r'\n\s*"ROS": self\.ros_page\(\),', '', s)
bad = '''            f"Bluetooth: {info['bluetooth']}",
            + (
                info["ros"]["distro"]
                if info["ros"]["installed"]
                else "Not installed"
            ),
'''
if bad in s:
    s = s.replace(bad, '''            f"Bluetooth: {info['bluetooth']}",
''')
open(p, "w", encoding="utf-8").write(s)
print("overlay main.py patched")
