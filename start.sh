#!/bin/sh
# 0. La repornirea containerului ramane fisierul de blocare al ecranului vechi;
#    il stergem, altfel Xvfb crede ca ecranul :0 e deja ocupat si nu porneste
rm -f /tmp/.X0-lock /tmp/.X11-unix/X0
# 1. Ecran virtual (nu exista monitor in container)
Xvfb :0 -screen 0 1024x768x24 &
# asteptam pana cand ecranul este gata (maxim 10 secunde)
for i in 1 2 3 4 5 6 7 8 9 10; do
    [ -e /tmp/.X11-unix/X0 ] && break
    sleep 1
done
# 2. Server VNC care transmite imaginea ecranului virtual
x11vnc -display :0 -forever -shared -nopw -quiet &
# 3. noVNC: transforma VNC in pagina web pe portul 6080
websockify --web /usr/share/novnc 6080 localhost:5900 &
# 4. Aplicatia de la Laboratorul 1
exec java -cp /app MainFrame
