import sys
import json
import threading
import websocket
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtGui import QPainter, QColor, QFont, QCursor
from PyQt6.QtWidgets import QApplication, QWidget, QLabel

# Crypto-Ticker
# Erstellt von Mirtox
# Erstelldatum 09.04.2025

class PriceSignal(QObject):
    price_update = pyqtSignal(str, float, float)

class AutoScrollOverlay(QWidget):
    def __init__(self, symbols):
        super().__init__()
        

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)# | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        # Bildschirmgröße setzen (z.B. 2. Bildschirm)
        screen = app.screens()[0]  # oder [0] für Hauptbildschirm
        self.setGeometry(screen.geometry())
        self.screen_width = self.width()
        self.screen_height = self.height()
       
        self.scroll_offset = 0
        self.scroll_speed = 2
        self.screen_ticker_size = 50
        self.timer = QTimer()
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)  # ~60 FPS

        self.symbols = symbols
        self.prices = {symbol: 0.0 for symbol in symbols}
        self.previous_prices = {symbol: 0.0 for symbol in symbols}

        self.price_signal = PriceSignal()
        self.price_signal.price_update.connect(self.update_price)

        threading.Thread(target=self.start_websocket, daemon=True).start()

        self.show()

    def tick(self):
        self.scroll_offset += self.scroll_speed
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        
        # Schriftart und -größe festlegen
        font = QFont('Arial', self.screen_ticker_size - 30)  # 'Arial' mit dynamischer Schriftgröße
        self.setFont(font)
      
        # Erstelle ein QLabel für die Anzeige des Textes
        self.label_Crypto = QLabel(self)
        self.label_Value = QLabel(self)
   
        # Bekomme den Mauszeiger
        pos = QCursor.pos()
        if pos.y() < self.screen_ticker_size + 20:
            y_pos = pos.y() - 10 - self.screen_ticker_size
        else:
            y_pos = 0
        
        # Zeichne Balken
        painter.begin(self)
        painter.setPen(QColor(0, 0, 0))  # Schwarze Farbe für den Rand
        painter.setBrush(QColor(0, 0, 0))  # Schwarze Farbe für die Füllung
        painter.drawRect(0, y_pos , self.screen_width, self.screen_ticker_size)  # Zeichnet ein Rechteck
        
        x = -self.scroll_offset
       
        while x < self.screen_width:
            y_offset = y_pos + (self.screen_ticker_size - 15)
             
            # Zeichne die Preise
            for symbol, price in self.prices.items():
                self.label_Crypto.setText(symbol + ': ')
                self.label_Value.setText(str(price))
                   
                painter.setFont(self.font())
                color = QColor('yellow')
                painter.setPen(color)
                painter.drawText(x, y_offset, self.label_Crypto.text())
                previous_price = self.previous_prices.get(symbol, price)
                color = QColor('green') if price >= previous_price else QColor('red')
                painter.setPen(color)
                painter.drawText(x + 170, y_offset, self.label_Value.text())
                x += 330

        painter.end()

    def update_price(self, symbol, price, previous_price):
        self.previous_prices[symbol] = previous_price
        self.prices[symbol] = price
        self.update()

    def on_message(self, ws, message):
        data = json.loads(message)
        stream = data['stream']
        symbol = stream.split('@')[0].upper()
        price = float(data['data']['c'])
        previous_price = self.prices.get(symbol, price)
        self.price_signal.price_update.emit(symbol, price, previous_price)

    def on_error(self, ws, error):
        print(f"Fehler: {error}")

    def on_close(self, ws, close_status_code, close_msg):
        print("Verbindung geschlossen")

    def on_open(self, ws):
        print("Verbindung hergestellt")

    def start_websocket(self):
        streams = '/'.join([f"{symbol.lower()}@ticker" for symbol in self.symbols])
        socket = f"wss://stream.binance.com:9443/stream?streams={streams}"

        ws = websocket.WebSocketApp(socket,
                                    on_open=self.on_open,
                                    on_message=self.on_message,
                                    on_error=self.on_error,
                                    on_close=self.on_close)
        ws.run_forever()

# App starten
app = QApplication(sys.argv)
symbole = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'BONKUSDT', 'CAKEUSDT']  # Symbole, die du überwachen möchtest
window = AutoScrollOverlay(symbole)
sys.exit(app.exec())
