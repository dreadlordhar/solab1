#!/bin/sh
# 1. Ecran virtual (nu exista monitor in container)
Xvfb :0 -screen 0 1024x768x24 &
sleep 1
# 2. Server VNC care transmite imaginea ecranului virtual
x11vnc -display :0 -forever -shared -nopw -quiet &
# 3. noVNC: transforma VNC in pagina web pe portul 6080
websockify --web /usr/share/novnc 6080 localhost:5900 &
# 4. Aplicatia de la Laboratorul 1
exec java -cp /app MainFrame
