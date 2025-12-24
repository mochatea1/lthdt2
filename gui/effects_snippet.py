from PyQt5 import QtWidgets, QtGui

def add_shadow(widget, radius=18, opacity=0.18, x=0, y=8):
    eff = QtWidgets.QGraphicsDropShadowEffect(widget)
    eff.setBlurRadius(radius)
    eff.setXOffset(x)
    eff.setYOffset(y)
    eff.setColor(QtGui.QColor(0, 0, 0, int(255 * opacity)))
    widget.setGraphicsEffect(eff)

def apply_effects(win):
    for c in [win.cardProducts, win.cardInventory, win.cardLowStock]:
        add_shadow(c)
    add_shadow(win.headerFrame, radius=22, opacity=0.22, y=10)

