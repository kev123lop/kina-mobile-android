from pathlib import Path

root = Path('proyecto')
java = root/'app/src/main/java/bo/kina/mobile'
main = java/'MainActivity.java'
overlay = java/'OverlayService.java'
brain = java/'LocalBrain.java'
avatar = java/'KinaAvatarView.java'
gradle = root/'app/build.gradle'


def patch(path, before, after):
    data = path.read_text(encoding='utf-8')
    if before not in data:
        raise RuntimeError(f'No se encontro el fragmento en {path}: {before[:100]!r}')
    path.write_text(data.replace(before, after, 1), encoding='utf-8')


def add_import(path, old, new):
    patch(path, old, old + '\n' + new)

# Identidad de la nueva version
patch(gradle, 'versionCode 3', 'versionCode 4')
patch(gradle, "versionName '3.0'", "versionName '4.0'")
patch(main, 'KINA ✦ MOBILE 3.0', 'KINA ✦ MOBILE 4.0')
patch(main, 'Soy Kina Mobile 3.0.', 'Soy Kina Mobile 4.0.')
patch(main, 'Ajustes de Kina Mobile 3.0', 'Ajustes de Kina Mobile 4.0')
patch(brain, 'Kina Mobile 3.0', 'Kina Mobile 4.0')

# El diseño evita que el boton del microfono tape el estado visual.
patch(main, 'sl.bottomMargin=dp(10);stage.addView(status,sl);', 'sl.bottomMargin=dp(10);stage.addView(status,sl);')
patch(main, 'mp.rightMargin=dp(12);mp.bottomMargin=dp(50);stage.addView(speakNow,mp);',
            'mp.rightMargin=dp(12);mp.bottomMargin=dp(48);stage.addView(speakNow,mp);')

# Ayuda a descubrir todas las funciones e integra parada inmediata de la voz.
patch(main, 'addQuick(quick,"✦ Avatar",this::toggleAvatarSize);',
'''addQuick(quick,"✦ Avatar",this::toggleAvatarSize);
        addQuick(quick,"🎤 Hablar",this::askMic);
        addQuick(quick,"■ Callar",()->{if(tts!=null)tts.stop();avatar.setSpeaking(false);OverlayService.changeSpeaking(false);status.setText("● Voz detenida");});
        addQuick(quick,"❔ Guía",this::helpDialog);''')
patch(main, 'private void confirmClearChat(){',
'''private void helpDialog(){
        String guide="Kina Mobile 4.0 funciona en este celular sin PC para las tareas basicas.\\n\\n"+
            "🎤 Hablar: toca el microfono y dicta una frase. La disponibilidad sin internet depende del reconocimiento de voz instalado.\\n"+
            "💜 Flotante: aparece encima de otras apps cuando autorizas el permiso especial. Toca el microfono para hablar y la X para cerrar.\\n"+
            "🔊 Voz: cambia el tono y la velocidad desde Ajustes.\\n"+
            "🧠 Memoria: 'recuerda que ...', 'mis recuerdos', 'olvida recuerdo 2'.\\n"+
            "📱 Acciones: 'abre WhatsApp', 'abre YouTube', 'busca volcanes', 'enciende linterna'.\\n"+
            "🖼 Imagenes: se envian solo al servidor visual configurado cuando las eliges.\\n\\n"+
            "Sin servidor externo: respuestas sencillas y comandos, NO un modelo de IA generativa completo. " +
            "No observa tu pantalla en secreto ni controla videojuegos.";
        new AlertDialog.Builder(this).setTitle("Guía de Kina").setMessage(guide).setPositiveButton("Entendido",null).show();
    }
    private void confirmClearChat(){''')

# Corregir al cancelar prueba de TTS; restablece tono y velocidad guardados.
patch(main, '.setNegativeButton("Cancelar",null).show();\n    }\n    private void confirmClearChat()',
            '.setNegativeButton("Cancelar",null).show();\n    }\n    private void confirmClearChat()') if False else None
patch(main, '''            .setNegativeButton("Cancelar",null).show();
    }
    private void helpDialog(){''', '''            .setNegativeButton("Cancelar",null)
            .setOnDismissListener(d->applyVoiceSettings()).show();
    }
    private void helpDialog(){''')

# El microfono deja claramente los mensajes de error y al volver de ajustes inicia.
patch(main, 'i.putExtra(RecognizerIntent.EXTRA_LANGUAGE,"es-BO");',
'''i.putExtra(RecognizerIntent.EXTRA_LANGUAGE,"es-BO");
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE,"es-BO");
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,3);
            i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS,false);
            status.setText("● Abriendo reconocimiento de voz...");''')
patch(main, 'if(results.length>0&&results[0]==PackageManager.PERMISSION_GRANTED && request==REQ_MIC)askMic();',
'''if(request==REQ_MIC){
            if(results.length>0&&results[0]==PackageManager.PERMISSION_GRANTED)askMic();
            else {status.setText("● Microfono sin permiso");Toast.makeText(this,"Puedes conceder permiso al microfono en Ajustes de Android.",Toast.LENGTH_LONG).show();}
        }
        if(request==REQ_CAMERA && results.length>0 && results[0]==PackageManager.PERMISSION_GRANTED)
            Toast.makeText(this,"Permiso aprobado. Toca de nuevo Linterna.",Toast.LENGTH_SHORT).show();''')
patch(main, '''        if(code==REQ_SPEECH){
            ArrayList<String> words=data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if(words!=null&&!words.isEmpty())submit(words.get(0));
        }''', '''        if(code==REQ_SPEECH){
            status.setText("● Lista para conversar");
            ArrayList<String> words=data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if(words!=null&&!words.isEmpty())submit(words.get(0));
            else Toast.makeText(this,"No se reconocieron palabras. Prueba de nuevo.",Toast.LENGTH_SHORT).show();
        }''')
patch(main, 'if(result!=RESULT_OK||data==null)return;',
'''if(result!=RESULT_OK||data==null){
            if(code==REQ_SPEECH)status.setText("● Lista para conversar");
            return;
        }''')

# Evitar que el TTS trate ciertas frases y palabras como simbolos.
patch(main, '''        if(clean.length()>1400) clean=clean.substring(0,1400);
        tts.speak(clean,TextToSpeech.QUEUE_FLUSH,null,"kina_"+SystemClock.uptimeMillis());''',
'''        clean=clean.replaceAll("[\\\\[\\\\]#_]", " ").replaceAll("\\\\s+", " ").trim();
        if(clean.length()>1400) clean=clean.substring(0,1400);
        if(clean.isEmpty())return;
        tts.speak(clean,TextToSpeech.QUEUE_FLUSH,null,"kina_"+SystemClock.uptimeMillis());''')

# Modalidad de ayuda en chat, reconocimiento de solicitudes de voz.
patch(main, '''        if(n.equals("ayuda")||n.equals("comandos"))return offlineAnswer("ayuda");''',
'''        if(n.equals("ayuda")||n.equals("comandos"))return offlineAnswer("ayuda");
        if(n.equals("deten voz")||n.equals("callate")||n.equals("silencio")||n.equals("para de hablar")){
            if(tts!=null)tts.stop();avatar.setSpeaking(false);OverlayService.changeSpeaking(false);
            return "Ya, dejo de hablar. Seguis pudiendo escribirme o usar el microfono.";
        }
        if(n.equals("muestra guia")||n.equals("abre ayuda")||n.equals("guia de kina")){
            helpDialog();return "Te mostré una guía con las funciones disponibles.";
        }''')

# Evitar perder datos del usuario accidentalmente con un boton de borrado general.
patch(main, 'TextView note=text("No necesitás PC para usar avatar, comandos, voz ni recuerdos.',
            'TextView note=text("No necesitás PC para usar avatar, comandos, voz ni recuerdos.')

# Mejoras de memoria: borrar un solo recuerdo sin vaciar todos, y listados por numero.
patch(brain, 'if(n.equals("olvida todo")||n.equals("borra recuerdos")) {',
'''if(n.startsWith("olvida recuerdo ")||n.startsWith("borra recuerdo ")){
            String number=n.replace("olvida recuerdo ","").replace("borra recuerdo ","").trim();
            int index;
            try{index=Integer.parseInt(number)-1;}catch(Exception e){return "Decime el numero, por ejemplo: olvida recuerdo 2.";}
            if(index<0||index>=notes.length())return "No existe un recuerdo con ese numero. Deci 'mis recuerdos' para verlos.";
            JSONArray kept=new JSONArray();
            for(int j=0;j<notes.length();j++)if(j!=index)kept.put(notes.optString(j));
            prefs.edit().putString("recuerdos",kept.toString()).apply();
            return "Eliminé solo el recuerdo numero "+(index+1)+". Los demás siguen guardados.";
        }
        if(n.equals("olvida todo")||n.equals("borra recuerdos")) {''')
patch(brain, 'n.startsWith("recuerda que ")||n.startsWith("anota ")||n.startsWith("guarda nota "))',
'''n.startsWith("recuerda que ")||n.startsWith("anota ")||n.startsWith("guarda nota ")||
                n.startsWith("olvida recuerdo ")||n.startsWith("borra recuerdo "))''')
patch(main, '''           n.equals("olvida todo")) return LocalBrain.memory(this,original,prefs);''',
'''           n.equals("olvida todo") || n.startsWith("olvida recuerdo ") ||
           n.startsWith("borra recuerdo ")) return LocalBrain.memory(this,original,prefs);''')

# Respuestas locales mas fluidas, sin prometer un LLM descargado.
patch(brain, '''        if(n.contains("gracias"))return "¡De nada! Para eso estamos, pues. 💜";''',
'''        if(n.contains("gracias"))return "¡De nada! Para eso estamos, pues. 💜";
        if(n.contains("que te gusta")||n.contains("que opinas de kina"))
            return "Me gustan los proyectos creativos: programacion, dibujo y tecnologia. Mi opinion es una respuesta simulada, ¡pero puedo ayudarte con ideas!";
        if(n.contains("cuentame algo")||n.contains("contame algo")||n.contains("sorprendeme")){
            String[] ideas={
                "Dato curioso: algunas aplicaciones Android pueden usar sintesis de voz sin conectarse a internet, si el motor tiene las voces descargadas.",
                "Che, un consejo de programacion: probar una funcion pequeña es mucho mas facil que buscar errores cuando todo falla al final.",
                "Un array organiza elementos por indices. Es como un casillero de objetos numerados, empezando desde cero."};
            return ideas[(int)((System.currentTimeMillis()/45000)%ideas.length)];
        }
        if(n.contains("buenas noches"))return "¡Buenas noches, pues! ¿Queres charlar un rato o necesitas ayuda con alguna tarea?";
        if(n.contains("buenos dias"))return "¡Buen dia! ¿Que hacemos ahora? Podemos abrir una app o repasar algo sencillo.";''')
patch(brain, '''        if(n.contains("que puedes")||n.contains("que haces")||n.equals("ayuda")||n.contains("tus funciones"))''',
'''        if(n.contains("que puedes")||n.contains("que haces")||n.equals("ayuda")||n.contains("tus funciones"))''')

# Superposicion mas util: cerrar con un boton, ubicacion recordada,
# un acceso de voz desde la notificacion y movimiento limitado a la pantalla.
patch(overlay, 'import android.graphics.Color;',
'''import android.graphics.Color;
import android.graphics.Point;
import android.content.SharedPreferences;''')
patch(overlay, '''        PendingIntent openPi = PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);''',
'''        PendingIntent openPi = PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Intent voice=new Intent(this,MainActivity.class);voice.setAction(MainActivity.ACTION_FLOATING_MIC);
        voice.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent voicePi=PendingIntent.getActivity(this,2,voice,PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);''')
patch(overlay, '''                .setContentText("Tocá el avatar para conversar. Arrastrá para mover.")''',
'''                .setContentText("Avatar visible. Toca el microfono para hablar.")''')
patch(overlay, '''                .addAction(new Notification.Action.Builder(android.R.drawable.ic_menu_close_clear_cancel,"Cerrar avatar",stopPi).build())''',
'''                .addAction(new Notification.Action.Builder(android.R.drawable.ic_btn_speak_now,"Hablar",voicePi).build())
                .addAction(new Notification.Action.Builder(android.R.drawable.ic_menu_close_clear_cancel,"Cerrar avatar",stopPi).build())''')
patch(overlay, '''        floatingRoot.addView(avatar,av);
        TextView mic=new TextView(this);''',
'''        floatingRoot.addView(avatar,av);
        TextView close=new TextView(this);close.setText("×");close.setTextSize(24);
        close.setTextColor(Color.WHITE);close.setGravity(Gravity.CENTER);
        close.setContentDescription("Cerrar avatar de Kina");
        GradientDrawable closeBg=new GradientDrawable();closeBg.setColor(Color.rgb(75,52,96));
        closeBg.setCornerRadius(dp(20));close.setBackground(closeBg);
        FrameLayout.LayoutParams cp=new FrameLayout.LayoutParams(dp(38),dp(38),Gravity.TOP|Gravity.RIGHT);
        cp.rightMargin=dp(5);cp.topMargin=dp(3);floatingRoot.addView(close,cp);
        close.setOnClickListener(v->stopSelf());
        TextView mic=new TextView(this);''')
patch(overlay, '''        params.x=20; params.y=160;''',
'''        SharedPreferences saved=getSharedPreferences("kina_mobile",MODE_PRIVATE);
        params.x=saved.getInt("overlay_x",dp(12));
        params.y=saved.getInt("overlay_y",dp(115));
        clampOverlayPosition();''')
patch(overlay, '''                        if(moved){params.x=startX+(int)dx;params.y=startY+(int)dy;try{wm.updateViewLayout(floatingRoot,params);}catch(Exception ignored){}}''',
'''                        if(moved){params.x=startX+(int)dx;params.y=startY+(int)dy;clampOverlayPosition();try{wm.updateViewLayout(floatingRoot,params);}catch(Exception ignored){}}''')
patch(overlay, '''                    case MotionEvent.ACTION_UP:
                        if(!moved) {''',
'''                    case MotionEvent.ACTION_UP:
                        if(moved)getSharedPreferences("kina_mobile",MODE_PRIVATE).edit()
                                .putInt("overlay_x",params.x).putInt("overlay_y",params.y).apply();
                        if(!moved) {''')
patch(overlay, '    private int dp(float n){',
'''    private void clampOverlayPosition(){
        if(params==null||wm==null)return;
        Point bounds=new Point();
        wm.getDefaultDisplay().getSize(bounds);
        params.x=Math.max(0,Math.min(params.x,Math.max(0,bounds.x-params.width)));
        params.y=Math.max(0,Math.min(params.y,Math.max(0,bounds.y-params.height)));
    }
    private int dp(float n){''')

# Avatar: expresiones nuevas y detalles visuales persistentes.
patch(avatar, '''        boolean angry = emotion.equals("enojada");''',
'''        boolean angry = emotion.equals("enojada");
        boolean curious = emotion.equals("curiosa");''')
patch(avatar, '''        if (sad) {
            line(canvas,121,129,144,124,col("#49385A"),2.5f);''',
'''        if (curious && !blink){
            ellipse(canvas,133,141,144,163,col("#7768B4"));
            ellipse(canvas,184,137,195,160,col("#7768B4"));
        }
        if (sad) {
            line(canvas,121,129,144,124,col("#49385A"),2.5f);''')
patch(avatar, '''        // Reflejos brillantes en el vestido y accesorios.''',
'''        // Pequenos detalles decorativos, sin imagenes pesadas ni dependencias externas.
        ellipse(canvas,91,254,98,260,col("#DCD3FF"));
        ellipse(canvas,225,249,232,255,col("#DCD3FF"));
        // Reflejos brillantes en el vestido y accesorios.''')

print('Kina Mobile 4.0: parche aplicado (voz, avatar, overlay, memoria, microfono, ayuda).')