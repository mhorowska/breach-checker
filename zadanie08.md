1. Nieudane uruchomienie pipeline (błąd htmlint):
https://github.com/mhorowska/breach-checker/actions/runs/48769124820

Błąd z logu:
```
L14 |        <h1>Breach Checker
        ^ Tag must be paired, missing: [ </h1> ], start tag match failed [ <h1> ] on line 14. (tag-pair)
```

Udane uruchomienie pipeline:
https://github.com/mhorowska/breach-checker/actions/runs/48773943684


W poprzedniej wersji pipeline'u job `verify` pobierał z rejestru tylko obraz backendu (`docker compose pull backend`), podczas gdy obraz frontendu był budowany lokalnie przez `docker compose up`. Oznacza to, że weryfikacja sprawdzała faktycznie tylko jeden z dwóch obrazów, które trafiają na produkcję.

W obecnej wersji job `verify` pobiera oba obrazy z rejestru (`docker compose pull backend frontend`) używając dokładnie tych samych tagów SHA, które zostały opublikowane w jobach `build-and-push` i `build-frontend`. Dzięki temu test dymny uruchamia dokładnie te same obrazy, które trafią do użytkowników, weryfikując kompletny stack produkcyjny. Dodatkowo etap `htmlint` w Dockerfile frontendu działa jako gate quality - błąd w HTML zatrzymuje build przed publikacją do rejestru, więc wadliwy obraz nigdy nie trafi do weryfikacji ani produkcji.

2. Nieudane uruchomienie z pominiętym promote:
https://github.com/mhorowska/breach-checker/actions/runs/48775108731

Udane uruchomienie z promote:
https://github.com/mhorowska/breach-checker/actions/runs/48775638500



Po nieudanym uruchomieniu tag `latest` backendu wskazywał na obraz z poprzedniego, zielonego commita (jeśli taki istniał) lub w ogóle nie istniał, podczas gdy tag SHA nowo zbudowanego (ale niesprawdzonego) obrazu już był opublikowany w rejestrze. Dla kogoś, kto pobiera obraz bez podawania tagu (czyli domyślnie `latest`), oznacza to, że otrzymuje starszą, sprawdzoną wersję zamiast najnowszego, potencjalnie wadliwego buildu. W nowej wersji pipeline'u tag `latest` jest nadawany dopiero przez job `promote` po przejściu weryfikacji, dzięki czemu zawsze wskazuje na ostatni zweryfikowany obraz i użytkownicy nie otrzymają przypadkiem niesprawdzonej wersji.


3. 

```
PS C:\Users\box\metody_lab\breach-checker> docker pull ghcr.io/mhorowska/breach-checker-backend:latest
latest: Pulling from mhorowska/breach-checker-backend
6e525f37661e: Pull complete
49877be426d8: Pull complete
6de07984398a: Pull complete
882fb3c080f8: Pull complete
79b2b61a6353: Pull complete
Digest: sha256:dffd5c2c848d3c0ad73189548544e2384294c1a9372d615526172df9cf7227aa
Status: Downloaded newer image for ghcr.io/mhorowska/breach-checker-backend:latest

PS C:\Users\box\metody_lab\breach-checker> docker pull ghcr.io/mhorowska/breach-checker-backend:3d512d1c69186fd415568401807d88231fd9a4a1
3d512d1c69186fd415568401807d88231fd9a4a1: Pulling from mhorowska/breach-checker-backend
Digest: sha256:dffd5c2c848d3c0ad73189548544e2384294c1a9372d615526172df9cf7227aa
Status: Downloaded newer image for ghcr.io/mhorowska/breach-checker-backend:3d512d1c69186fd415568401807d88231fd9a4a1

PS C:\Users\box\metody_lab\breach-checker> docker images --digests ghcr.io/mhorowska/breach-checker-backend
REPOSITORY                                 TAG                                        DIGEST                                                                    IMAGE ID       CREATED         SIZE
ghcr.io/mhorowska/breach-checker-backend   3d512d1c69186fd415568401807d88231fd9a4a1   sha256:dffd5c2c848d3c0ad73189548544e2384294c1a9372d615526172df9cf7227aa   dffd5c2c848d   7 minutes ago   211MB
ghcr.io/mhorowska/breach-checker-backend   latest                                     sha256:dffd5c2c848d3c0ad73189548544e2384294c1a9372d615526172df9cf7227aa   dffd5c2c848d   7 minutes ago   211MB

PS C:\Users\box\metody_lab\breach-checker> docker push ghcr.io/mhorowska/breach-checker-backend:latest
The push refers to repository [ghcr.io/mhorowska/breach-checker-backend]
unauthorized: unauthenticated: User cannot be authenticated with the token provided.
```



Digest (sha256:dffd5c2c848d3c0ad73189548544e2384294c1a9372d615526172df9cf7227aa) jest identyczny dla obu tagów (`latest` i SHA commita), co potwierdza że oba wskazują na dokładnie ten sam obraz - różne nazwy tagów to tylko aliasy do tego samego contentu. Polecenie `docker pull` zadziałało bez logowania, ponieważ pakiet jest publiczny i każdy może pobierać obrazy, natomiast `docker push` się nie powiódł, bo publikowanie wymaga autoryzacji. Token z zakresem `write:packages` użyty w kroku logowania pipeline'u (secrets.GITHUB_TOKEN) daje uprawnienia do zapisu w rejestrze GHCR, umożliwiając automatyczne publikowanie nowych wersji obrazów bez ręcznej interwencji.
