from nav import snap, state
im=snap()
for i in range(5):
    if state(im,'paused'):
        print("paused")
        break
    if state(im,'list') or state(im,'info') or state(im,'menu') or sum(im.getpixel((236,29)))<220:
        print("check")
        break
    im=snap('esc',.31)
