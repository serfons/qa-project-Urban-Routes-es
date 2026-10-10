 Proyecto Urban Routes - Pruebas automatizadas

 Descripción

En este proyecto hice pruebas automatizadas para Urban Routes, una aplicación web donde se puede pedir un taxi. Las pruebas hacen lo mismo que haría una persona en la página: poner la dirección, elegir la tarifa Comfort, escribir el teléfono, agregar una tarjeta, dejarle un mensaje al conductor, pedir una manta y pañuelos, pedir dos helados y por último pedir el taxi.

Cada paso tiene su propia prueba, y cada una comprueba con un `assert` que la acción se hizo bien. También hay una prueba que revisa que aparezca el modal de búsqueda de taxi y otra que espera a que aparezca la información del conductor.

 Tecnologías y técnicas

- Python
- Selenium WebDriver con Google Chrome
- pytest para correr las pruebas
- Patrón Page Object Model: los localizadores y las acciones de la página están en la clase `UrbanRoutesPage`, y las pruebas están en la clase `TestUrbanRoutes`
- Esperas explícitas (`WebDriverWait`) para que el código espere a que los elementos estén listos antes de usarlos
- Localizadores por ID, XPath, selector CSS y nombre de clase
- La función `retrieve_phone_code()` saca el código de confirmación del teléfono a partir de los registros de red de Chrome

## Archivos

- `main.py`: la función para obtener el código, la clase de la página y las pruebas
- `data.py`: la URL de la aplicación y los datos que usan las pruebas (direcciones, teléfono, tarjeta y mensaje)

## Cómo ejecutar las pruebas

1. Tener instalados Python y Google Chrome.
2. Instalar las librerías:

```
pip install selenium pytest
```

3. Abrir `data.py` y poner en `urban_routes_url` la URL del servidor que esté activo.
4. Correr las pruebas desde la carpeta del proyecto:

```
pytest main.py
```

Con `pytest -v main.py` se ve el resultado de cada prueba por separado.
