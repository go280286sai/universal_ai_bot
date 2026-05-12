FROM webdevops/nginx
COPY nginx.conf /etc/nginx/nginx.conf
COPY ui/build /usr/share/nginx/html