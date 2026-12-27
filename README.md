<a id="es"></a>
**ES** | [EN](#en)

# Arachnida

Dos herramientas de línea de comandos en Python para obtener información de una web y de sus imágenes. `spider` recorre una web y descarga las imágenes que encuentra. `scorpion` lee los metadatos de esas imágenes: fechas, tamaño, modelo de cámara y otros datos que no se ven a simple vista. Es un proyecto de la piscina de ciberseguridad de 42.

Nota: 100/100

## Tecnologías

- Python 3.10 o superior (las anotaciones de tipo usan la sintaxis `X | None`)
- `requests` para las peticiones HTTP
- `beautifulsoup4` con el parser `html.parser` para leer el HTML
- `Pillow` para abrir imágenes y leer sus metadatos
- Biblioteca estándar: `argparse`, `pathlib`, `collections.deque`, `urllib.parse`, `datetime`

[Ejemplo](#es-example) · [Inicio rápido](#es-start) · [Cómo funciona](#es-how) · [Conceptos nuevos](#es-concepts)

<a id="es-example"></a>
## Ejemplo

`spider` recorre una web de prueba hasta el nivel 2. Salida recortada:

```console
$ python3 ex01/spider.py -r -l 2 -p ./imagenes http://127.0.0.1:8765
[⌛] Starting spider on: http://127.0.0.1:8765 | Max depth: 2
[❕] [Level 1/2] Crawling: http://127.0.0.1:8765/gatos/
[✅] Found 2 valid images at this level
[✅] Downloaded: gato.bmp -> imagenes/gato.bmp
[❕] [Level 2/2] Crawling: http://127.0.0.1:8765/perros/
[✅] Downloaded: perro.gif -> imagenes/perro.gif
```

`scorpion` muestra lo que guarda una foto hecha con el móvil. Salida recortada:

```console
$ python3 ex02/Scorpion.py ex02/Test_images/Phone_photo.jpg
====== Phone_photo.jpg ======
Size:           2.66 MB
Modified:       02/12/2026 17:52:50
Format:         JPEG
Dimension:      3072x4080
Make: Nothing
Model: Nothing Phone (3a)
DateTime: 2026:12:02 10:29:23
```

<a id="es-start"></a>
## Inicio rápido

Hace falta Python 3.10 o superior. Descargar el proyecto:

```bash
git clone https://github.com/Kenobiiii/Arachnida.git && cd Arachnida
```

Crear un entorno virtual e instalar las dependencias:

```bash
python3 -m venv venv && source venv/bin/activate
```

```bash
pip install requests beautifulsoup4 pillow
```

Descargar las imágenes de una web, siguiendo sus enlaces hasta dos niveles:

```bash
python3 ex01/spider.py -r -l 2 -p ./imagenes example.com
```

Ver los metadatos de las imágenes de prueba:

```bash
python3 ex02/Scorpion.py ex02/Test_images/*
```

Opciones de `spider`:

| Opción | Qué hace |
| --- | --- |
| `-r` | Sigue los enlaces de la página |
| `-l N` | Profundidad máxima, solo con `-r` (5 por defecto) |
| `-p RUTA` | Carpeta de destino, se crea si no existe (`./data/` por defecto) |

Si la URL no empieza por `http://` o `https://`, se le añade `https://`. `scorpion` acepta uno o varios archivos.

<a id="es-how"></a>
## Cómo funciona

### spider

```mermaid
flowchart LR
    A[Cola de páginas] --> B[Descargar el HTML]
    B --> C[Buscar imágenes]
    C --> D[Descargar las nuevas]
    D --> E[Buscar enlaces del mismo dominio]
    E --> A
```

`spider` recibe una URL y descarga en una carpeta (`./data/` por defecto) todas las imágenes `.jpg`, `.jpeg`, `.png`, `.gif` y `.bmp` que encuentra. Sin `-r` solo procesa la página inicial. Con `-r` sigue los enlaces de la página hasta el nivel indicado con `-l` (5 por defecto).

El recorrido es en anchura: una cola guarda pares `(url, nivel)` y se procesan todas las páginas de un nivel antes de pasar al siguiente. La primera versión era recursiva y la cambié a una cola para recorrer la web nivel a nivel: con recursión se baja hasta el fondo de una rama antes de ver el resto de páginas del primer nivel.

Para cada página, `download_html` hace la petición y devuelve el HTML junto con la URL final tras las redirecciones. Después, `extract_images_from_url` saca las imágenes de las etiquetas `<img>` y `extract_page_links` saca los enlaces de las etiquetas `<a>`. Cada imagen nueva se descarga con `download_img`.

Algunas decisiones que tomé durante el desarrollo:

- El dominio permitido se toma de la URL final de la primera página, no de la que escribe el usuario. Si `example.com` redirige a `www.example.com`, comparar con el dominio original descartaría todos los enlaces internos.
- Solo se siguen enlaces `http` y `https` del mismo dominio, y se les quita el fragmento `#...` para no visitar la misma página varias veces.
- Hay un conjunto de páginas visitadas y otro de imágenes descargadas, para no repetir trabajo.
- Las peticiones llevan un `User-Agent` de navegador, porque algunas webs rechazan el que trae `requests` por defecto. También llevan timeout (5 s para páginas, 10 s para imágenes), para que una web que no responde no congele el programa.
- Si la conexión por `https` falla por SSL o por conexión, se reintenta con `http`.

### scorpion

`scorpion` recibe uno o varios archivos. Primero comprueba que cada uno existe y que tiene una extensión soportada. Si no, muestra un error y pasa al siguiente. De cada archivo válido muestra:

1. Datos del sistema de archivos: tamaño en B, KB o MB, fecha de creación, de modificación y de último acceso.
2. Datos de la imagen: formato, dimensiones y modo de color.
3. Metadatos: los campos de `img.info` (salvo los que son bytes o diccionarios) y las etiquetas EXIF con su nombre legible.

<a id="es-concepts"></a>
### Conceptos nuevos

**Peticiones HTTP y códigos de estado.** Una petición HTTP devuelve un código que indica el resultado: 200 es correcto, 403 prohibido, 404 no encontrado, 500 error del servidor. `spider` solo usa la respuesta si el código es 200. El orden de los `except` importa: `Timeout` va antes que `ConnectionError` porque `ConnectTimeout` hereda de las dos clases.

```python
response = requests.get(url, headers=HEADERS, timeout=5.0)
if response.status_code == 200:
    return response.text, response.url
```

**Parseo de HTML.** El HTML se convierte en un árbol de etiquetas con BeautifulSoup, y así se pueden buscar etiquetas y leer sus atributos sin usar expresiones regulares sobre el texto.

```python
soup = BeautifulSoup(html_content, 'html.parser')
img_label = soup.find_all('img')
```

**URLs relativas y absolutas.** En una página, el `src` de una imagen puede ser `/img/foto.png` o `../foto.png`. `urljoin` lo convierte en una URL completa a partir de la URL de la página. `urlparse` separa la URL en partes: la extensión se comprueba solo en la ruta, así que `foto.jpg?width=300` también se acepta.

```python
absolute_url = urljoin(base_url, src)
if urlparse(absolute_url).path.lower().endswith(VALID_EXTENSIONS):
    images_url.add(absolute_url)
```

**Búsqueda en anchura (BFS).** Es una forma de recorrer un grafo (aquí, páginas unidas por enlaces) visitando primero todos los nodos a distancia 1, luego a distancia 2, etc. Se implementa con una cola FIFO. `deque.popleft()` saca el elemento más antiguo en tiempo constante, cosa que una lista normal no hace.

```python
queue = deque([(start_url, 0)])
while queue:
    current_url, current_level = queue.popleft()
    ...
    if current_level < max_level:
        for link in child_links:
            if link not in visited_urls:
                queue.append((link, current_level + 1))
```

**Metadatos EXIF.** Las cámaras y los móviles guardan dentro de la imagen datos como la marca y el modelo del dispositivo, la fecha o la ubicación GPS. Pillow los devuelve como pares `número de etiqueta: valor`, y `ExifTags.TAGS` traduce el número a un nombre legible.

```python
exif = img.getexif()
for tag_id, value in exif.items():
    print(f"{ExifTags.TAGS.get(tag_id, tag_id)}: {value}")
```

**Metadatos del sistema de archivos.** `Path.stat()` devuelve el tamaño y las fechas de un archivo. La fecha de creación no existe en todos los sistemas: en macOS está en `st_birthtime`, pero en Linux `st_ctime` es la fecha del último cambio de metadatos. Por eso `scorpion` muestra "Created" o "Changed" según lo que tenga disponible.

```python
if hasattr(img_stat, "st_birthtime"):
    label = "Created"
    created = img_stat.st_birthtime
else:
    label = "Changed"
    created = img_stat.st_ctime
```

## Estructura

```
Arachnida/
├── ex01/
│   └── spider.py        descarga de imágenes de una web
└── ex02/
    ├── Scorpion.py      lectura de metadatos de imágenes
    └── Test_images/     una imagen de cada formato soportado
```

<a id="en"></a>
[ES](#es) | **EN**

# Arachnida

Two command line tools in Python to get information from a website and its images. `spider` crawls a website and downloads the images it finds. `scorpion` reads the metadata of those images: dates, size, camera model and other data that cannot be seen at first glance. It is a 42 cybersecurity piscine project.

Grade: 100/100

## Technologies

- Python 3.10 or later (type hints use the `X | None` syntax)
- `requests` for HTTP requests
- `beautifulsoup4` with the `html.parser` parser to read HTML
- `Pillow` to open images and read their metadata
- Standard library: `argparse`, `pathlib`, `collections.deque`, `urllib.parse`, `datetime`

[Example](#en-example) · [Quick start](#en-start) · [How it works](#en-how) · [New concepts](#en-concepts)

<a id="en-example"></a>
## Example

`spider` crawls a test website down to level 2. Trimmed output:

```console
$ python3 ex01/spider.py -r -l 2 -p ./images http://127.0.0.1:8765
[⌛] Starting spider on: http://127.0.0.1:8765 | Max depth: 2
[❕] [Level 1/2] Crawling: http://127.0.0.1:8765/gatos/
[✅] Found 2 valid images at this level
[✅] Downloaded: gato.bmp -> images/gato.bmp
[❕] [Level 2/2] Crawling: http://127.0.0.1:8765/perros/
[✅] Downloaded: perro.gif -> images/perro.gif
```

`scorpion` shows what a phone photo stores. Trimmed output:

```console
$ python3 ex02/Scorpion.py ex02/Test_images/Phone_photo.jpg
====== Phone_photo.jpg ======
Size:           2.66 MB
Modified:       02/12/2026 17:52:50
Format:         JPEG
Dimension:      3072x4080
Make: Nothing
Model: Nothing Phone (3a)
DateTime: 2026:12:02 10:29:23
```

<a id="en-start"></a>
## Quick start

You need Python 3.10 or later. Download the project:

```bash
git clone https://github.com/Kenobiiii/Arachnida.git && cd Arachnida
```

Create a virtual environment and install the dependencies:

```bash
python3 -m venv venv && source venv/bin/activate
```

```bash
pip install requests beautifulsoup4 pillow
```

Download the images of a website, following its links down to two levels:

```bash
python3 ex01/spider.py -r -l 2 -p ./images example.com
```

See the metadata of the test images:

```bash
python3 ex02/Scorpion.py ex02/Test_images/*
```

Options of `spider`:

| Option | What it does |
| --- | --- |
| `-r` | Follows the links of the page |
| `-l N` | Maximum depth, only with `-r` (5 by default) |
| `-p PATH` | Destination folder, created if missing (`./data/` by default) |

If the URL does not start with `http://` or `https://`, `https://` is added. `scorpion` accepts one or more files.

<a id="en-how"></a>
## How it works

### spider

```mermaid
flowchart LR
    A[Page queue] --> B[Download the HTML]
    B --> C[Find images]
    C --> D[Download the new ones]
    D --> E[Find links on the same domain]
    E --> A
```

`spider` takes a URL and saves every `.jpg`, `.jpeg`, `.png`, `.gif` and `.bmp` image it finds into a folder (`./data/` by default). Without `-r` it only processes the starting page. With `-r` it follows the page's links down to the level set with `-l` (5 by default).

The crawl is breadth-first: a queue holds `(url, level)` pairs, and every page on one level is processed before moving to the next. The first version was recursive, and I switched to a queue to crawl the site level by level: recursion goes all the way down one branch before looking at the rest of the first-level pages.

For each page, `download_html` makes the request and returns the HTML together with the final URL after redirects. Then `extract_images_from_url` collects images from `<img>` tags and `extract_page_links` collects links from `<a>` tags. Each new image is downloaded with `download_img`.

Some decisions I made along the way:

- The allowed domain comes from the final URL of the first page, not the one the user types. If `example.com` redirects to `www.example.com`, comparing against the original domain would discard every internal link.
- Only `http` and `https` links on the same domain are followed, and the `#...` fragment is stripped so the same page isn't visited twice.
- One set tracks visited pages and another tracks downloaded images, to avoid repeated work.
- Requests send a browser `User-Agent`, because some sites reject the default one from `requests`. They also have a timeout (5 s for pages, 10 s for images), so a site that doesn't answer can't freeze the program.
- If an `https` connection fails with an SSL or connection error, it retries over `http`.

### scorpion

`scorpion` takes one or more files. It first checks that each one exists and has a supported extension. If not, it prints an error and moves on to the next. For each valid file it shows:

1. File system data: size in B, KB or MB, and creation, modification and last access dates.
2. Image data: format, dimensions and colour mode.
3. Metadata: the fields in `img.info` (except bytes and dictionaries) and the EXIF tags with readable names.

<a id="en-concepts"></a>
### New concepts

**HTTP requests and status codes.** An HTTP request returns a code describing the result: 200 is OK, 403 forbidden, 404 not found, 500 server error. `spider` only uses the response when the code is 200. The order of the `except` blocks matters: `Timeout` comes before `ConnectionError` because `ConnectTimeout` inherits from both.

```python
response = requests.get(url, headers=HEADERS, timeout=5.0)
if response.status_code == 200:
    return response.text, response.url
```

**HTML parsing.** BeautifulSoup turns the HTML into a tree of tags, so tags can be searched and their attributes read without running regular expressions over the raw text.

```python
soup = BeautifulSoup(html_content, 'html.parser')
img_label = soup.find_all('img')
```

**Relative and absolute URLs.** On a page, an image's `src` can be `/img/photo.png` or `../photo.png`. `urljoin` turns it into a full URL based on the page's URL. `urlparse` splits the URL into parts, so the extension is checked on the path only and `photo.jpg?width=300` is still accepted.

```python
absolute_url = urljoin(base_url, src)
if urlparse(absolute_url).path.lower().endswith(VALID_EXTENSIONS):
    images_url.add(absolute_url)
```

**Breadth-first search (BFS).** A way of walking a graph (here, pages connected by links) that visits every node at distance 1 first, then distance 2, and so on. It uses a FIFO queue. `deque.popleft()` removes the oldest item in constant time, which a plain list can't do.

```python
queue = deque([(start_url, 0)])
while queue:
    current_url, current_level = queue.popleft()
    ...
    if current_level < max_level:
        for link in child_links:
            if link not in visited_urls:
                queue.append((link, current_level + 1))
```

**EXIF metadata.** Cameras and phones store data inside the image such as the device make and model, the date or the GPS location. Pillow returns it as `tag number: value` pairs, and `ExifTags.TAGS` maps each number to a readable name.

```python
exif = img.getexif()
for tag_id, value in exif.items():
    print(f"{ExifTags.TAGS.get(tag_id, tag_id)}: {value}")
```

**File system metadata.** `Path.stat()` returns a file's size and timestamps. Creation time isn't available everywhere: macOS has `st_birthtime`, but on Linux `st_ctime` is the time of the last metadata change. That's why `scorpion` prints "Created" or "Changed" depending on what is available.

```python
if hasattr(img_stat, "st_birthtime"):
    label = "Created"
    created = img_stat.st_birthtime
else:
    label = "Changed"
    created = img_stat.st_ctime
```

## Structure

```
Arachnida/
├── ex01/
│   └── spider.py        downloads images from a website
└── ex02/
    ├── Scorpion.py      reads image metadata
    └── Test_images/     one image of each supported format
```
