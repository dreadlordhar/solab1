# ---------- Etapa 1: compilarea codului Java ----------
FROM eclipse-temurin:21-jdk-alpine AS build
WORKDIR /src
COPY src/*.java ./
# tempCodeRunnerFile.java e o copie lasata de VS Code (clasa TimerPeriodic duplicata)
RUN rm -f tempCodeRunnerFile.java && javac -d /out *.java

# ---------- Etapa 2: imaginea finala (fara compilator) ----------
FROM alpine:3.20
# JRE pentru rulare + ecran virtual (Xvfb) + server VNC + noVNC (VNC in browser) + fonturi
RUN apk add --no-cache openjdk21-jre xvfb x11vnc novnc websockify font-dejavu \
 && printf '<meta http-equiv="refresh" content="0; url=vnc.html?autoconnect=true&resize=scale">' \
    > /usr/share/novnc/index.html
COPY --from=build /out /app
COPY start.sh /start.sh
RUN sed -i 's/\r$//' /start.sh

ENV DISPLAY=:0
EXPOSE 6080
CMD ["sh", "/start.sh"]
