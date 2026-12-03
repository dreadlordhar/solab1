Laboratorul 7 SO - Crearea containerilor. Virtualizare in Docker
Zaicico Axinia, gr. IA-242 - optiunea dificila

Structura
  site/      containerul cv-site: index.html + Nginx (proxy spre celelalte containere)
  imagini/   containerul cv-imagini: fotografia, fundalul si icoanele SVG
  css/       containerul cv-css: foaia de stil style.css
  lab1/      containerul cv-lab1: Lab 1 (Java Swing, timere) in browser prin noVNC
  docker-compose.yml   descrie cele 4 containere, reteaua cv-net si volumul cv-logs
  raport_fig/          schema si capturile folosite in raport

Pornire (Docker Desktop trebuie sa ruleze)
  docker compose up -d --build
  site-ul CV:  http://localhost:8080
  Lab 1:       http://localhost:8080/lab1/vnc.html?autoconnect=true&path=lab1/websockify
               (sau butonul "Deschide Lab 1 in browser" de pe site)

Verificare
  docker compose ps
  docker stats --no-stream
  curl.exe -sI http://localhost:8080/css/style.css     (antetul X-Container arata containerul)

Registry local (versionarea imaginilor)
  docker run -d --name registry-local -p 5000:5000 -v registry-data:/var/lib/registry registry:2
  docker tag lab7/cv-site:1.0 localhost:5000/cv-site:1.0
  docker push localhost:5000/cv-site:1.0
  curl.exe -s http://localhost:5000/v2/_catalog

Oprire
  docker compose down          (volumul cv-logs ramane)
  docker compose down -v       (sterge si volumul)
