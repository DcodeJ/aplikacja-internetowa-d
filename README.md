# Aplikacja Internetowa - Wersja D
Gotowe aplikacje zadań 1-12 z wersji D. Każde zadanie ma osobny folder i własną bazę danych. Aplikacje uruchamia się pojedynczo.

# Potrzeby
- Python 3.12.
- PowerShell & przeglądarka internetowa.
- Dostęp do internetu, żeby zainstalować pakiety.

# Uruchomienie
- W głównym folderze projektu uruchomić PowerShella.
- Sprawdzić wersję Pythona: py -3.12 --version
- PowerShell komenda do uruchomienia programu: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\zadanie_01\start.ps1`.
- Element `XX` można traktować jako zmienną do uruchamiania 01-12 zadań `.\zadanie_XX\start.ps1`.
- Po uruchomieniu wejdź na `http://127.0.0.1:8000`. Dokumentacja API jest pod adresem `http://127.0.0.1:8000/docs`. 
- Skrót `CTRL+C` zatrzymuje hostowanie. Należy zatrzymać poprzednie zadanie, przed rozpoczęciem następnej. Wszystkie aplikacje w tym projekcie korzystają z portu 8000. 

# Lista Zadań
- `zadanie_01` | Rejestr zgłoszeń serwisowych | Dodawanie zgłoszeń, zmiana statusu i liczenie dni od utworzenia.
- `zadanie_02` | Katalog podręczników z ocenami | Wspólny katalog podręczników, oceny użytkowników i ranking.
- `zadanie_03` | Zapisy na zawody | Tworzenie zawodów oraz zapisy z kontrolą liczby wolnych miejsc.
- `zadanie_04` | Kolejka do rampy rozładunkowej | Ustawianie transportów w kolejce według priorytetu i daty.
- `zadanie_05` | Karta paliwowa kierowcy | Doładowania, tankowania i obliczanie aktualnego salda.
- `zadanie_06` | Wynajem sprzętu scenicznego | Obliczanie kosztu wynajmu na podstawie liczby dni.
- `zadanie_07` | Ścieżka wdrożenia pracownika | Lista kroków wdrożenia z zależnościami i postępem.
- `zadanie_08` | Przeglądy w budynku | Kontrola terminów przeglądów i odnawianie wpisów.
- `zadanie_09` | Wymiana nadwyżek między lokalami | Dodawanie ofert "oddam" i "potrzebuję" oraz łączenie pasujących ofert.
- `zadanie_10` | Wypożyczalnia aparatury pomiarowej | Wypożyczanie urządzeń, zwroty i sprawdzanie opóźnień.
- `zadanie_11` | Rezerwacja boisk miejskich | Rezerwowanie terminów bez nakładania się godzin na tym samym boisku.
- `zadanie_12` | Wydatki na kolekcję | Obliczanie kosztu na osobę i podsumowanie wydatków według kategorii.