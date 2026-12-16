# Presentación NP78 × Marca

Presentación animada de patrocinio para Nicolás Pino (NP78, Fórmula 2). Es una página web estática: no necesita PowerPoint, ni instalar nada, ni compilar. Se ve en cualquier navegador.

En línea: https://np78-presentacion.vercel.app

---

## Adaptarla a una marca (lo único que hay que tocar)

Todo se cambia en **un solo archivo: `assets/config.js`**. No hace falta tocar `index.html`.

### 1. Nombre de la marca

En `assets/config.js`, cambia el texto de `marca`:

```js
marca: 'Copec',
```

Reemplaza "Marca" en las slides 3, 8, 9, 10, 14, 15, 24 y 28. En los títulos sale en mayúsculas ("NP78 & COPEC"). Si el nombre es largo, la línea se achica sola para no salirse de su caja.

### 2. Logo

1. Copia el logo en la carpeta `assets/marca/`. Usa un PNG o SVG con **fondo transparente**.
2. En `assets/config.js`, escribe su ruta:

```js
logo: 'assets/marca/logo.png',
logoEnBlanco: true,   // true = lo pinta blanco (recomendado: todos los fondos son oscuros)
```

Aparece en las slides 1, 14, 15, 17 y 31. Se ajusta solo al espacio sin deformarse. Si `logo` queda vacío, se ve el recuadro punteado "LOGO".

### 3. Fotos de las slides grises

Las slides 1, 3, 8, 9, 10, 14, 15 y 30 están en gris porque llevan la foto de cada marca.

1. Copia las fotos en `assets/fotos/`. Lo ideal es JPG horizontal de 1920 × 1080 px o más, de menos de 500 KB cada una.
2. En `assets/config.js`, escribe la ruta en el número de slide que corresponde:

```js
fotos: {
  1:  'assets/fotos/portada.jpg',
  3:  'assets/fotos/slide-03.jpg',
  8:  '',          // vacío = sigue gris
  ...
},
```

La foto se recorta sola para llenar la pantalla. Los textos, líneas y cajas del diseño quedan encima. En la slide 1, la foto aparece con la animación de la estela.

### 4. (Opcional) Oscurecer las fotos

Si una foto es muy clara y el texto no se lee bien, sube el número (0 = nada, 1 = negro):

```js
oscurecer: {
  general: 0.35,   // todas las fotos
  1: 0,            // la portada ya trae degradados
  9: 0.5           // ejemplo: solo la slide 9 más oscura
}
```

### 5. Ver los cambios

- **En el computador:** abre la carpeta en VS Code y usa la extensión *Live Server* (clic derecho en `index.html` → "Open with Live Server"). También sirve `npx serve` en la terminal. Abrir `index.html` con doble clic también funciona en la mayoría de los navegadores.
- **En línea:** haz commit y push a `main`. Si el proyecto de Vercel está conectado a este repo, se publica solo en 1 minuto. Si no, se vuelve a publicar desde el panel de Vercel: *Deployments* → *Redeploy*.

Para tener una versión por marca sin pisar la original, crea una rama (`marca-copec`) o un fork del repo. Cada rama de Vercel tiene su propio link de vista previa.

---

## Controles de la presentación

| Acción | Teclado | Mouse / táctil |
|---|---|---|
| Siguiente | → · AvPág | clic, botón › o deslizar a la izquierda |
| Anterior | ← · RePág | botón ‹ o deslizar a la derecha |
| Pausar / reanudar | espacio | botón ⏸ |
| Repetir animación | R | botón ↻ |
| Pantalla completa | F | botón ⛶ |

En el celular se ve mejor en horizontal.

---

## Estructura

```
index.html            la presentación (animaciones, transiciones, controles)
assets/config.js      ← marca, logo y fotos (lo que se edita)
assets/marca/         ← aquí va el logo
assets/fotos/         ← aquí van las fotos
assets/deck-data.js   posiciones de cada línea de texto de las slides 3–31 (generado)
assets/sN-bg.*        fondo de cada slide (PNG transparente en las slides con foto)
assets/sN-tx.png      textos de cada slide en alta resolución
assets/gsap.min.js    librería de animación (GSAP 3.12.5)
assets/fonts/         Bebas Neue y Montserrat
herramientas/         scripts que generaron los archivos desde el PDF (no se publican)
```

Las imágenes y los textos se sacaron del PDF original, así que **para cambiar otros textos** (no la marca) hay que editar el PDF y volver a generar los archivos con `herramientas/`. Ver `herramientas/LEEME.md`.

Tecnología: HTML + CSS + JavaScript sin frameworks, GSAP para las animaciones y Canvas para la estela de la portada. Funciona como sitio estático en Vercel, Cloudflare Pages, Netlify o GitHub Pages.
