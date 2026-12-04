1. 
Wyniki skanów obrazów produkcyjnych po `--pull`:

# breach-checker-frontend:prod (wszystkie)
breach-checker-frontend:prod (alpine 3.24.4)
Total: 13 (HIGH: 13, CRITICAL: 0)

# breach-checker-frontend:prod (--ignore-unfixed)
breach-checker-frontend:prod (alpine 3.24.4)
Total: 13 (HIGH: 13, CRITICAL: 0)

# breach-checker-backend:prod (wszystkie)
breach-checker-backend:prod (debian 13.8)
Total: 54 (HIGH: 54, CRITICAL: 0)

# breach-checker-backend:prod (--ignore-unfixed)
breach-checker-backend:prod (debian 13.8)
Total: 7 (HIGH: 7, CRITICAL: 0)

Flaga --pull wyraźnie zmieniła wynik dla frontendu – pobrała nowszą wersję obrazu bazowego nginx:alpine (Alpine 3.24.4 zamiast 3.24.3), co zmniejszyło liczbę podatności z 24 do 13 i wyeliminowało podatność CRITICAL. W przypadku backendu wynik pozostał bez zmian (54 podatności, w tym 7 z poprawką), ponieważ obraz bazowy python:3.12-slim (Debian 13.8) był już w najnowszej dostępnej wersji.

2.

PS C:\Users\box\metody_lab\breach-checker> docker compose ps -a
...
backend-1  | FileNotFoundError: [Errno 2] No usable temporary directory found in ['/tmp', '/var/tmp', '/usr/tmp', '/app']


PS C:\Users\box\metody_lab\breach-checker> docker compose exec backend touch /etc/test
touch: cannot touch '/etc/test': Read-only file system

What's next:
    Debug this Compose error with Gordon → docker ai "help me fix this compose error"

PS C:\Users\box\metody_lab\breach-checker> docker compose exec backend grep CapEff /proc/1/status
CapEff: 0000000000000000

PS C:\Users\box\metody_lab\breach-checker> docker compose exec backend pytest
 
tests/test_check.py ........                                                           [100%]

===================================== 8 passed in 0.21s ======================================

read_only blokuje zapis w systemie plików kontenera (atakujący nie podmieni ani nie dopisze plików), cap_drop: ALL odbiera procesowi wszystkie uprawnienia jądra Linux (capabilities), a no-new-privileges blokuje eskalację uprawnień (np. przez bity SUID). W przeciwieństwie do USER appuser (który ogranicza tylko uprawnienia właściciela/grupy, więc proces nadal mógłby pisać w katalogach dostępnych dla każdego), read_only: true wymusza tryb tylko do odczytu na poziomie całego systemu plików kontenera

3.
PS C:\Users\box\mw-kurs\lab07-sekret> docker history sekret-demo:plik
IMAGE          CREATED          CREATED BY                                      SIZE      COMMENT
2d7b518a328b   16 seconds ago   RUN /bin/sh -c rm /tmp/klucz.txt # buildkit     8.19kB    buildkit.dockerfile.v0
<missing>      16 seconds ago   RUN /bin/sh -c test -s /tmp/klucz.txt && ech…   4.1kB     buildkit.dockerfile.v0
<missing>      17 seconds ago   COPY klucz.txt /tmp/klucz.txt # buildkit        12.3kB    buildkit.dockerfile.v0
<missing>      4 weeks ago      CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      ADD alpine-minirootfs-3.22.8-x86_64.tar.gz /…   8.97MB    buildkit.dockerfile.v0


tajny-klucz-MICHALINA

























Instrukcja RUN rm nie usuwa pliku z wcześniejszej warstwy obrazu (tworzy jedynie nową warstwę z oznaczeniem jego usunięcia), dlatego oryginał nadal znajduje się w archiwum obrazu i można go odzyskać poleceniem docker save. Klucz potrzebny podczas budowania należało przekazać bezpiecznie za pomocą flagi docker build --secret oraz instrukcji RUN --mount=type=secret, dzięki czemu jest dostępny wyłącznie w trakcie wykonywania tego jednego kroku i nie trafia do żadnej warstwy ani historii obrazu.