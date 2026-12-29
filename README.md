# Studio Auto Detailingu – aplikacja webowa

Aplikacja webowa do rezerwacji usług auto detailingu z modułem sklepu internetowego.
Projekt zrealizowany w ramach pracy inżynierskiej: Projekt i implementacja aplikacji
webowej do rezerwacji usług auto
detailingu z modułem sklepu
internetowego, Politechnika Częstochowska, 2027.

## Funkcjonalności

- **Konta użytkowników**: rejestracja, logowanie, role klienta i pracownika.
- **Rezerwacje**: wybór usługi i wolnego terminu, kontrola kolizji i godzin otwarcia,
  lista rezerwacji klienta, anulowanie do 24 h przed wizytą.
- **Kalendarz**: tygodniowy harmonogram rezerwacji dla pracowników.
- **Sklep**: katalog produktów z kategoriami, koszyk, składanie zamówień
  z kontrolą stanów magazynowych, historia zamówień.
- **Panel administracyjny**: zarządzanie usługami, produktami, rezerwacjami i zamówieniami.

## Technologie

- Python 3.14, Django 6.1
- SQLite
- Bootstrap 5.3
- Pillow (obsługa zdjęć), python-dotenv (zmienne środowiskowe)
- Narzędzia programisty: Black (formatowanie kodu)

## Uruchomienie (Windows / PowerShell)

```powershell
git clone https://github.com/igors2004/auto-detailing_app
cd auto-detailing_app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

W pliku `.env` ustaw własny `SECRET_KEY`. Nowy klucz można wygenerować poleceniem:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Następnie:

```powershell
python manage.py migrate
python manage.py loaddata demo_data.json
Copy-Item -Recurse demo_media media
python manage.py createsuperuser
python manage.py runserver
```

Aplikacja będzie dostępna pod adresem http://127.0.0.1:8000/, a panel administracyjny
pod adresem http://127.0.0.1:8000/admin/.

Dane demonstracyjne zawierają usługi, kategorie i produkty wraz ze zdjęciami.

### Źródła zdjęć

Zdjęcia produktów pochodzą z serwisu [Unsplash](https://unsplash.com) (licencja Unsplash):

- [Quick Detailer](https://unsplash.com/photos/a-man-waxing-a-car-in-a-garage-d9KJ5aIx27E)
- [Wosk](https://unsplash.com/photos/water-droplets-on-blue-waxed-surface-BacgPmJPIVU)
- [Tapicerka](https://unsplash.com/photos/a-woman-in-a-green-shirt-and-black-gloves-vacuuming-a-gray-ottoman-5TXz228u4eo)

## Testy

```powershell
python manage.py test
```

## Struktura projektu

| Katalog | Zawartość |
|---|---|
| `config/` | ustawienia i główny routing projektu |
| `core/` | strona główna, kontakt, szablon bazowy, wspólne komponenty |
| `accounts/` | rejestracja i logowanie |
| `bookings/` | usługi, rezerwacje, godziny otwarcia, kalendarz |
| `shop/` | produkty, koszyk, zamówienia |

## Autor

Igor Suchański