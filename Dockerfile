FROM php:8.2-apache

# Install ModSecurity and iptables (Active Response Tool)
RUN apt-get update && apt-get install -y \
    libapache2-mod-security2 \
    modsecurity-crs \
    iptables \
    && rm -rf /var/lib/apt/lists/*

# Enable ModSecurity
RUN a2enmod security2

# Copy vulnerable app
COPY vuln.php /var/www/html/vuln.php

# Setup default ModSec config
RUN cp /etc/modsecurity/modsecurity.conf-recommended /etc/modsecurity/modsecurity.conf && \
    sed -i 's/SecRuleEngine DetectionOnly/SecRuleEngine DetectionOnly/g' /etc/modsecurity/modsecurity.conf

# Expose port 80
EXPOSE 80
