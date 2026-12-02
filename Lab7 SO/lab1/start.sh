#!/bin/sh
# 1. ecran virtual X11 de dimensiunea ferestrei aplicatiei
Xvfb :0 -screen 0 650x500x24 -nolisten tcp &
sleep 1
# 2. aplicatia Swing din Lab 1
java -cp /app MainFrame &
# 3. server VNC care partajeaza ecranul virtual (doar local in container)
x11vnc -display :0 -forever -shared -nopw -localhost -rfbport 5900 -quiet &
# 4. noVNC: client VNC in browser, prin websocket, pe portul 6080
exec websockify --web /usr/share/novnc 6080 localhost:5900
