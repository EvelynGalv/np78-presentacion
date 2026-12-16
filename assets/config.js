/* =====================================================================
   CONFIGURACIÓN DE LA PRESENTACIÓN — lo único que hay que tocar
   para adaptarla a cada marca. Guardar el archivo y recargar la página.
   ===================================================================== */
window.CONFIG = {

  /* Nombre de la marca. Reemplaza "Marca" (y "MARCA" en los títulos)
     en todas las slides donde aparece: 3, 8, 9, 10, 14, 15, 24 y 28. */
  marca: 'Marca',

  /* Logo de la marca. Aparece en las slides 1, 14, 15, 17 y 31.
     Usar un PNG o SVG con fondo transparente, por ejemplo: 'assets/marca/logo.png'
     Vacío = se ve el recuadro punteado "LOGO". */
  logo: '',

  /* true = muestra el logo en blanco (sirve si el logo es de color o negro,
     porque todos los fondos son oscuros). false = colores originales. */
  logoEnBlanco: false,

  /* Fotos de las slides que hoy son gris. Vacío = gris.
     Las fotos se recortan solas para llenar la pantalla (como "cover").
     Recomendado: JPG horizontal de 1920 × 1080 px o más, menos de 500 KB.
     Ejemplo:  3: 'assets/fotos/slide-03.jpg' */
  fotos: {
    1:  '',   // portada (la foto entra con la estela)
    3:  '',   // NP78 & Marca
    8:  '',   // Branding
    9:  '',   // Experiencias
    10: '',   // Dentro de Marca
    14: '',   // Massiva × nico pino × Logo
    15: '',   // Ejemplo de campaña
    30: ''    // Acceso promocional
  },

  /* Cuánto se oscurece cada foto para que el texto se lea (0 = nada, 1 = negro).
     Si una slide no aparece aquí se usa el valor "general". */
  oscurecer: {
    general: 0.35,
    1: 0     // la portada ya trae degradados arriba y abajo
  }
};
