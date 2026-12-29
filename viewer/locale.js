// Match in browser preference order, including ca-ES-valencia.
const language=[...(navigator.languages||[]),navigator.language]
 .map(code=>code?.toLowerCase().split('-')[0]).find(code=>['en','es','ca'].includes(code))||'en';
document.documentElement.lang=language;
const translations={
 'València':['Valencia','València'],
 'Ciutat de les Arts i les Ciències':['Ciudad de las Artes y las Ciencias','Ciutat de les Arts i les Ciències'],
 'Interactive 3D model of the City of Arts and Sciences':['Modelo 3D interactivo de la Ciudad de las Artes y las Ciencias','Model 3D interactiu de la Ciutat de les Arts i les Ciències'],
 'Preparing the campus…':['Preparando la visita…','Preparant la visita…'],
 'Start tour':['Iniciar visita','Inicia la visita'],
 'Pause':['Pausar','Pausa'],
 'Resume':['Continuar','Continua'],
 'Tour complete':['Fin de la visita','Fi de la visita'],
 'Return to overview':['Volver a la vista general','Torna a la vista general'],
 'Free flight':['Vuelo libre','Vol lliure'],
 'Overview':['Vista general','Vista general'],
 'Museu':['Museo','Museu'],
 'Entrance':['Entrada','Entrada'],
 'Restaurant':['Restaurante','Restaurant'],
 'Aviary':['Aviario','Aviari'],
 'Dolphinarium':['Delfinario','Dofinari'],
 'Oceanogràfic views':['Vistas del Oceanogràfic','Vistes de l’Oceanogràfic'],
 'Jump to a landmark':['Ir a un lugar','Ves a un lloc'],
 ' m above pools':[' m sobre el agua',' m sobre l’aigua'],
 'Inspect trencadís':['Ver trencadís','Mostra el trencadís'],
 'Toggle ceramic detail (T)':['Mostrar u ocultar el trencadís (T)','Mostra o amaga el trencadís (T)'],
 'Back to ':['Volver · ','Torna · '],
 'Controls and settings':['Controles y ajustes','Controls i ajustos'],
 'Controls and settings (?)':['Controles y ajustes (?)','Controls i ajustos (?)'],
 'Toggle fullscreen':['Alternar pantalla completa','Activa o desactiva la pantalla completa'],
 'Fullscreen (F)':['Pantalla completa (F)','Pantalla completa (F)'],
 'Fullscreen unavailable':['Pantalla completa no disponible','Pantalla completa no disponible'],
 'Face north':['Orientar al norte','Orienta al nord'],
 'Move closer':['Acercar','Acosta'],
 'Move back':['Alejar','Allunya'],
 'Descend':['Bajar','Baixa'],
 'Forward':['Avanzar','Avança'],
 'Climb':['Subir','Puja'],
 'Left':['Izquierda','Esquerra'],
 'Back':['Retroceder','Retrocedix'],
 'Right':['Derecha','Dreta'],
 'Close':['Cerrar','Tanca'],
 'Flight controls':['Controles de vuelo','Controls de vol'],
 'Drag':['Arrastrar','Arrossega'],
 'Orbit the focal point':['Girar alrededor de un punto','Gira al voltant d’un punt'],
 'Middle drag / Shift + drag':['Arrastrar con el botón central o con Mayús','Arrossega amb el botó central o amb Maj'],
 'Pan the view':['Desplazar la vista','Desplaça la vista'],
 'Right drag / arrows':['Botón derecho / flechas','Botó dret / fletxes'],
 'Look around':['Mirar alrededor','Mira al voltant'],
 'Wheel / pinch':['Rueda / pellizco','Roda / pessic'],
 'Fly forward or back, past the orbit target':['Avanzar o retroceder más allá del punto de giro','Avança o retrocedix més enllà del punt de gir'],
 'Fly forward, back / strafe':['Avanzar, retroceder / moverse de lado','Avança, retrocedix / mou-te de costat'],
 'Descend / climb':['Bajar / subir','Baixa / puja'],
 'Shift':['Mayús','Maj'],
 'Fly faster':['Volar más rápido','Vola més ràpid'],
 'Overview / landmarks':['Vista general / lugares','Vista general / llocs'],
 'Inspect trencadís where available':['Ver el trencadís donde esté disponible','Mira el trencadís on estiga disponible'],
 'Space / Esc':['Espacio / Esc','Espai / Esc'],
 'Play or pause / exit tour':['Iniciar o pausar / salir de la visita','Inicia o pausa / ix de la visita'],
 'Fullscreen / hide controls':['Pantalla completa / ocultar controles','Pantalla completa / amaga els controls'],
 'Pan & zoom speed':['Velocidad de movimiento y zoom','Velocitat de moviment i zoom'],
 'Precise':['Precisa','Precisa'],
 'Fast':['Rápida','Ràpida'],
 'Faster':['Muy rápida','Molt ràpida'],
 'Model detail':['Detalle del modelo','Detall del model'],
 'Detailed':['Detallado','Detallat'],
 'Lightweight':['Ligero','Lleuger'],
 'Try the guided flight, or steer freely through the model. There are no collision barriers. Press 0 to return to the overview.':['Haz la visita guiada o vuela a tu aire. Puedes atravesar los edificios. Pulsa 0 para volver a la vista general.','Fes la visita guiada o vola al teu aire. Pots travessar els edificis. Prem 0 per a tornar a la vista general.'],
 'Drag to orbit · Pinch to zoom · Hold arrows to fly':['Arrastra para girar · Pellizca para cambiar el zoom · Mantén pulsadas las flechas para volar','Arrossega per a girar · Pessiga per a fer zoom · Mantín premudes les fletxes per a volar'],
 'Drag to orbit   ·   Shift + drag to pan   ·   Scroll to zoom   ·   WASD to fly':['Arrastra para girar · Mayús + arrastrar para desplazar · Rueda para el zoom · WASD para volar','Arrossega per a girar · Maj + arrossega per a desplaçar · Roda per al zoom · WASD per a volar'],
 'Further references':['Otras referencias','Altres referències'],
 'Sources':['Fuentes','Fonts'],
 'Sources and credits':['Fuentes y créditos','Fonts i crèdits'],
 'Map data':['Cartografía','Cartografia'],
 'OpenStreetMap contributors':['colaboradores de OpenStreetMap','col·laboradors d’OpenStreetMap'],
 'Aerial imagery and elevation':['Ortofotos y altitudes','Ortofotos i altituds'],
 'Architecture and dimensions':['Arquitectura y dimensiones','Arquitectura i dimensions'],
 'Ceramic finishes':['Revestimientos cerámicos','Revestiments ceràmics'],
 'Exterior study in metres. Height is relative to the pools. Geometry, finishes and terrain are approximate.':['Modelo exterior en metros. Las alturas se miden desde el nivel de los estanques. La geometría, los acabados y el terreno son aproximados.','Model exterior en metres. Les altures es mesuren des del nivell dels estanys. La geometria, els acabats i el terreny són aproximats.'],
 'Model unavailable. Reload to try again.':['No se ha podido cargar el modelo. Recarga la página.','No s’ha pogut carregar el model. Torna a carregar la pàgina.'],
 'Graphics context lost. Reload the page to resume.':['Se ha perdido la conexión gráfica. Recarga la página.','S’ha perdut la connexió gràfica. Torna a carregar la pàgina.'],
 'WebGL 2 is unavailable. Open this file in a current browser with hardware acceleration enabled.':['WebGL 2 no está disponible. Usa un navegador actualizado con aceleración por hardware.','WebGL 2 no està disponible. Usa un navegador actualitzat amb acceleració per maquinari.'],
 'Reflection buffer unavailable':['No se pueden mostrar los reflejos','No es poden mostrar els reflexos'],
 'Shadow buffer unavailable':['No se pueden mostrar las sombras','No es poden mostrar les ombres'],
 'This viewer expects translation-only campus nodes.':['Transformación de modelo incompatible.','Transformació de model incompatible.'],
 'Missing UV coordinates on ':['Faltan coordenadas UV en ','Falten coordenades UV en ']
};
function tr(key){
 return language==='en'?key:translations[key]?.[language==='es'?0:1]??key;
}
document.title=tr('València')+' · '+tr('Ciutat de les Arts i les Ciències');
for(const el of document.querySelectorAll('body *:not(script)')){
 for(const attr of ['title','aria-label'])if(el.hasAttribute(attr))el.setAttribute(attr,tr(el.getAttribute(attr)));
 for(const node of el.childNodes){
  if(node.nodeType!==Node.TEXT_NODE)continue;
  const key=node.data.trim();
  if(key&&translations[key])node.data=node.data.replace(key,tr(key));
 }
}
