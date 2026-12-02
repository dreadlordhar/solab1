# Containerul cv-lab1: Lab 1 (Java Swing, timere) rulat in browser prin noVNC

# Etapa 1: compilarea codului si crearea unui JRE minim (doar modulul java.desktop)
FROM alpine:3.20 AS build
# reincercari: oglinda Alpine poate intrerupe descarcarea
RUN for i in 1 2 3 4 5; do apk add --no-cache openjdk21-jdk && break; sleep 5; done \
 && test -x /usr/lib/jvm/java-21-openjdk/bin/jlink
# objcopy (binutils) este necesar pentru jlink --strip-debug
RUN for i in 1 2 3 4 5; do apk add --no-cache binutils && break; sleep 5; done
ENV PATH=/usr/lib/jvm/java-21-openjdk/bin:$PATH
WORKDIR /src
COPY src/*.java ./
RUN javac -d /app *.java \
 && jlink --add-modules java.desktop --strip-debug --no-man-pages \
          --no-header-files --compress=zip-9 --output /jre

# Etapa 2: imaginea finala, fara JDK si fara codul sursa
FROM alpine:3.20
LABEL autor="Zaicico Axinia, IA-242" rol="Lab 1 SO in browser"
RUN for i in 1 2 3 4 5; do apk add --no-cache xvfb x11vnc novnc websockify font-dejavu \
        fontconfig libxext libxrender libxtst libxi tzdata && break; sleep 5; done \
 && command -v Xvfb && command -v x11vnc \
 && adduser -D -u 1000 lab1 \
 && mkdir -p /tmp/.X11-unix && chmod 1777 /tmp/.X11-unix
COPY --from=build /jre /opt/jre
COPY --from=build /app /app
COPY start.sh /start.sh
ENV PATH=/opt/jre/bin:$PATH DISPLAY=:0 TZ=Europe/Chisinau
USER lab1
EXPOSE 6080
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --start-interval=1s CMD wget -q -O /dev/null http://127.0.0.1:6080/vnc.html || exit 1
CMD ["sh", "/start.sh"]
