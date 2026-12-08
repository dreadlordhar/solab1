# Containerul 2: serveste doar imaginile site-ului
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY *.svg *.jpg /usr/share/nginx/html/
EXPOSE 80
