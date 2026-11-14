import sys
import os
import random
import ctypes
from ctypes import wintypes
from PyQt6.QtWidgets import QApplication, QWidget, QSystemTrayIcon, QMenu
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QPixmap, QIcon, QAction

# Настройки Win32 API для пропуска кликов мыши сквозь окно
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020

def resource_path(relative_path):
    """Позволяет находить файлы даже после сборки в .exe"""
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

class Snowflake:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.reset(random_y=True)

    def reset(self, random_y=False):
        self.x = random.uniform(0, self.screen_width)
        self.y = random.uniform(0, self.screen_height) if random_y else random.uniform(-50, -10)
        self.size = random.uniform(2.5, 6.5)
        self.speed_y = random.uniform(1.0, 3.2)
        self.speed_x = random.uniform(-0.6, 0.6)
        self.alpha = random.randint(160, 255)

    def update(self):
        self.y += self.speed_y
        self.x += self.speed_x
        if self.y > self.screen_height:
            self.reset()

class NewYearOverlay(QWidget):
    def __init__(self):
        super().__init__()
        
        screen = QApplication.primaryScreen().geometry()
        self.screen_w = screen.width()
        self.screen_h = screen.height()

        # Прозрачное окно поверх всех окон без рамок
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setGeometry(0, 0, self.screen_w, self.screen_h)

        # Загружаем шапочку
        hat_path = resource_path("hat.png")
        self.hat_pixmap = QPixmap(hat_path)
        if not self.hat_pixmap.isNull():
            self.hat_pixmap = self.hat_pixmap.scaled(
                36, 36, 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )

        # Создаем снежинки
        self.snowflakes = [Snowflake(self.screen_w, self.screen_h) for _ in range(160)]

        # Таймер для анимации (60 FPS)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(16)

        self.start_btn_rect = self.find_start_button()

    def showEvent(self, event):
        super().showEvent(event)
        hwnd = int(self.winId())
        styles = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, styles | WS_EX_LAYERED | WS_EX_TRANSPARENT)

    def find_start_button(self):
        """Ищет координаты кнопки Пуск в Windows 11/10"""
        user32 = ctypes.windll.user32
        taskbar = user32.FindWindowW("Shell_TrayWnd", None)
        if taskbar:
            start_btn = user32.FindWindowExW(taskbar, None, "Start", None)
            if start_btn:
                rect = wintypes.RECT()
                user32.GetWindowRect(start_btn, ctypes.byref(rect))
                return (rect.left, rect.top, rect.right, rect.bottom)
        return None

    def update_animation(self):
        for flake in self.snowflakes:
            flake.update()
        self.start_btn_rect = self.find_start_button()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Рисуем снег
        painter.setPen(Qt.PenStyle.NoPen)
        for flake in self.snowflakes:
            painter.setBrush(QColor(255, 255, 255, flake.alpha))
            painter.drawEllipse(int(flake.x), int(flake.y), int(flake.size), int(flake.size))

        # 2. Рисуем шапочку на значке Windows
        if not self.hat_pixmap.isNull() and self.start_btn_rect:
            left, top, right, bottom = self.start_btn_rect
            # Смещение под синий логотип Windows 11
            hat_x = left + 4
            hat_y = top - 11
            painter.drawPixmap(hat_x, hat_y, self.hat_pixmap)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    overlay = NewYearOverlay()
    overlay.show()

    # Добавляем иконку в системный трей (возле часов), чтобы удобно закрывать программу
    tray_icon = QSystemTrayIcon(QIcon(resource_path("hat.png")), app)
    tray_menu = QMenu()
    quit_action = QAction("Убрать новогодний вайб (Выход)", app)
    quit_action.triggered.connect(app.quit)
    tray_menu.addAction(quit_action)
    tray_icon.setContextMenu(tray_menu)
    tray_icon.setToolTip("Новогодний вайб Windows")
    tray_icon.show()

    sys.exit(app.exec())
