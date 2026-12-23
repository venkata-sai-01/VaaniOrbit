FROM nginxinc/nginx-unprivileged:alpine
COPY studio.html /usr/share/nginx/html/index.html
COPY studio.css web.js jobs.js model.js walkthrough.mp4 laptop.mp4 /usr/share/nginx/html/
EXPOSE 8080
