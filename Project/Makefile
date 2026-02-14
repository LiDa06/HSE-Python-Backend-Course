.PHONY: run migrate makemigrations superuser shell test requirements install docker-up docker-down

run:
	cd backend && python manage.py runserver

migrate:
	cd backend && python manage.py migrate

makemigrations:
	cd backend && python manage.py makemigrations

superuser:
	cd backend && python manage.py createsuperuser

shell:
	cd backend && python manage.py shell

test:
	cd backend && python manage.py test

requirements:
	cd backend && pip freeze > requirements.txt

install:
	cd backend && pip install -r requirements.txt

docker-up:
	cd storage && ./start.sh

docker-down:
	cd storage && docker-compose down