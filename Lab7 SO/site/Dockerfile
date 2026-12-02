# Containerul 1 - cv-site: pagina HTML si proxy-ul catre celelalte containere
FROM nginx:1.27-alpine-slim
LABEL autor="Zaicico Axinia, IA-242" rol="pagina HTML a CV-ului"
COPY nginx.conf /etc/nginx/conf.d/default.conf
# optimizare: un singur proces worker (implicit cate unul pe nucleu)
RUN sed -i "s/^worker_processes.*/worker_processes 1;/" /etc/nginx/nginx.conf
COPY index.html /usr/share/nginx/html/index.html
EXPOSE 80
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --start-interval=1s CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
