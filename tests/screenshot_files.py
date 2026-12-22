"""Makes a drawn picture with YOLO labels, for the screenshot in the README."""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QImage, QPainter, QPolygonF

folder = sys.argv[1]
W, H = 1000, 640
image = QImage(W, H, QImage.Format_RGB32)
p = QPainter(image)
p.setRenderHint(QPainter.Antialiasing)
p.fillRect(0, 0, W, 420, QColor('#bfe3f5'))
p.fillRect(0, 420, W, 220, QColor('#8d99a6'))
p.setPen(Qt.NoPen)
for x in range(20, W, 160):
    p.setBrush(QColor('#eef2f5'))
    p.drawRect(x, 520, 90, 12)
boxes = []


def box(c, x, y, w, h):
    boxes.append('%d %.6f %.6f %.6f %.6f' % (c, (x + w / 2) / W, (y + h / 2) / H, w / W, h / H))


for x, color in ((90, '#d6453d'), (420, '#2f6fb3')):  # cars
    p.setBrush(QColor(color))
    p.drawRoundedRect(QRectF(x, 420, 260, 80), 18, 18)
    p.drawPolygon(QPolygonF([QPointF(x + 45, 425), QPointF(x + 85, 370), QPointF(x + 180, 370), QPointF(x + 220, 425)]))
    p.setBrush(QColor('#222831'))
    p.drawEllipse(QRectF(x + 35, 475, 50, 50))
    p.drawEllipse(QRectF(x + 175, 475, 50, 50))
    box(0, x, 370, 260, 155)
p.setBrush(QColor('#7a5230'))
p.drawRect(800, 290, 30, 150)
p.setBrush(QColor('#3f9b57'))
p.drawEllipse(QRectF(725, 130, 180, 190))
box(1, 725, 130, 180, 310)
p.end()
for name in ('street-1.png', 'street-2.png', 'street-3.png'):
    image.save(os.path.join(folder, name))
for name in ('street-1.txt', 'street-2.txt'):
    with open(os.path.join(folder, name), 'w') as f:
        f.write('\n'.join(boxes) + '\n')
with open(os.path.join(folder, 'classes.txt'), 'w') as f:
    f.write('car\ntree\n')
for name in ('test.512.512.bmp', 'test.512.512.txt'):
    os.remove(os.path.join(folder, name))
