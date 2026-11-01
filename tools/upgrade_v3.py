from pathlib import Path

root=Path("proyecto")
main=root/"app/src/main/java/bo/kina/mobile/MainActivity.java"
overlay=root/"app/src/main/java/bo/kina/mobile/OverlayService.java"
gradle=root/"app/build.gradle"
brain=root/"app/src/main/java/bo/kina/mobile/LocalBrain.java"

def change(s,a,b):
    if a not in s:
        raise RuntimeError("No se encontró el fragmento esperado: "+a[:75])
    return s.replace(a,b,1)

s=main.read_text(encoding="utf-8")
s=change(s,"import android.speech.tts.TextToSpeech;","import android.speech.tts.TextToSpeech;\nimport android.speech.tts.Voice;\nimport android.widget.SeekBar;")
s=change(s,"public final class MainActivity extends Activity {","public final class MainActivity extends Activity {\n    public static final String ACTION_FLOATING_MIC=\"bo.kina.mobile.OPEN_MIC\";")
s=change(s,"        initTts(); ui.postDelayed(idleRunnable,15000);","        initTts(); ui.postDelayed(idleRunnable,15000);\n        if(ACTION_FLOATING_MIC.equals(getIntent().getAction()))ui.postDelayed(this::askMic,500);")
s=change(s,"    private int dp(float n){","    @Override protected void onNewIntent(Intent intent){\n        super.onNewIntent(intent);setIntent(intent);\n        if(ACTION_FLOATING_MIC.equals(intent.getAction()))ui.postDelayed(this::askMic,350);\n    }\n\n    private int dp(float n){")
s=change(s,'TextView title=text("KINA ✦ MOBILE 2.0",18,WHITE);','TextView title=text("KINA ✦ MOBILE 3.0",18,WHITE);')
s=change(s,"stage.addView(status,sl);",'''stage.addView(status,sl);
        Button speakNow=button("🎤 HABLAR");
        speakNow.setContentDescription("Hablar con Kina usando el microfono");
        speakNow.setBackground(shape(Color.rgb(171,74,150),19));
        FrameLayout.LayoutParams mp=new FrameLayout.LayoutParams(dp(113),dp(45),Gravity.RIGHT|Gravity.BOTTOM);
        mp.rightMargin=dp(12);mp.bottomMargin=dp(50);stage.addView(speakNow,mp);
        speakNow.setOnClickListener(v->askMic());''')
s=change(s,'String clean=value.replaceAll("https?://\\\\S+","enlace");', '''String clean=value.replaceAll("https?://\\\\S+","un enlace").replace("*","")
                .replaceAll("\\\\p{So}"," ").replaceAll("\\\\s+"," ").trim();''')
s=change(s,'''                Locale bolivia=new Locale("es","BO");int supported=tts.setLanguage(bolivia);
                if(supported==TextToSpeech.LANG_MISSING_DATA||supported==TextToSpeech.LANG_NOT_SUPPORTED)
                    tts.setLanguage(new Locale("es","ES"));
                tts.setPitch(1.16f);tts.setSpeechRate(1.02f);ttsReady=true;''', '''                configureVoiceEngine();ttsReady=true;''')
s=change(s,"    private void submit(String text){",'''    private void configureVoiceEngine(){
        Locale[] locales={new Locale("es","BO"),new Locale("es","MX"),new Locale("es","ES")};
        for(Locale locale:locales){
            int result=tts.setLanguage(locale);
            if(result!=TextToSpeech.LANG_MISSING_DATA && result!=TextToSpeech.LANG_NOT_SUPPORTED)break;
        }
        try{
            Voice selected=null;int score=-100;
            if(tts.getVoices()!=null)for(Voice v:tts.getVoices()){
                if(v.getLocale()==null || !"es".equals(v.getLocale().getLanguage()) || v.isNetworkConnectionRequired())continue;
                String country=v.getLocale().getCountry();
                int candidate=v.getQuality()+("BO".equals(country)?300:"MX".equals(country)?200:"ES".equals(country)?100:0);
                if(candidate>score){score=candidate;selected=v;}
            }
            if(selected!=null)tts.setVoice(selected);
        }catch(Exception ignored){}
        applyVoiceSettings();
    }
    private void applyVoiceSettings(){
        if(tts==null)return;
        tts.setPitch(prefs.getFloat("voice_pitch",1.30f));
        tts.setSpeechRate(prefs.getFloat("voice_rate",0.96f));
    }

    private void submit(String text){''')
s=change(s,'CheckBox voice=new CheckBox(this);voice.setText("Respuestas habladas");voice.setChecked(prefs.getBoolean("voice",true));form.addView(voice);', '''CheckBox voice=new CheckBox(this);voice.setText("Respuestas habladas");voice.setChecked(prefs.getBoolean("voice",true));form.addView(voice);
        form.addView(text("Tono kawaii: ajustá qué tan aguda es la voz",13,MUTED));
        SeekBar pitch=new SeekBar(this);pitch.setMax(55);pitch.setProgress(Math.max(0,Math.min(55,Math.round((prefs.getFloat("voice_pitch",1.30f)-1.0f)*100))));form.addView(pitch);
        form.addView(text("Velocidad: más lenta = más clara y suave",13,MUTED));
        SeekBar speed=new SeekBar(this);speed.setMax(40);speed.setProgress(Math.max(0,Math.min(40,Math.round((prefs.getFloat("voice_rate",0.96f)-0.80f)*100))));form.addView(speed);
        Button test=button("🔊 Escuchar prueba de voz");form.addView(test,lp(-1,45));
        test.setOnClickListener(v->{if(ttsReady){tts.setPitch(1.0f+pitch.getProgress()/100f);tts.setSpeechRate(0.80f+speed.getProgress()/100f);tts.speak("¡Holaaa! Soy Kina. ¿Qué hacemos hoy? ¡Chura, qué emoción!",TextToSpeech.QUEUE_FLUSH,null,"kina_test");}else Toast.makeText(this,"La voz aun no esta disponible",Toast.LENGTH_SHORT).show();});''')
s=change(s,'.putBoolean("voice",voice.isChecked()).putBoolean("comments",comments.isChecked()).apply();','''.putBoolean("voice",voice.isChecked()).putBoolean("comments",comments.isChecked())
                        .putFloat("voice_pitch",1.0f+pitch.getProgress()/100f)
                        .putFloat("voice_rate",0.80f+speed.getProgress()/100f).apply();
                applyVoiceSettings();''')
s=s.replace("Soy Kina Mobile 2.0.","Soy Kina Mobile 3.0.")
main.write_text(s,encoding="utf-8")

s=overlay.read_text(encoding="utf-8")
s=change(s,"import android.graphics.PixelFormat;",'''import android.graphics.PixelFormat;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.widget.FrameLayout;
import android.widget.TextView;''')
s=change(s,"    private KinaAvatarView avatar;","    private KinaAvatarView avatar;\n    private FrameLayout floatingRoot;")
s=change(s,'''        avatar = new KinaAvatarView(this);
        avatar.setEmotion("feliz");
        int width = dp(184), height = dp(205);''', '''        floatingRoot=new FrameLayout(this);
        avatar = new KinaAvatarView(this);
        avatar.setEmotion("feliz");
        FrameLayout.LayoutParams av=new FrameLayout.LayoutParams(dp(220),dp(230),Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        floatingRoot.addView(avatar,av);
        TextView mic=new TextView(this);mic.setText("🎤");mic.setTextSize(27);mic.setGravity(Gravity.CENTER);
        mic.setContentDescription("Hablar con Kina");
        GradientDrawable bg=new GradientDrawable();bg.setColor(Color.rgb(174,72,153));bg.setCornerRadius(dp(32));
        bg.setStroke(dp(2),Color.rgb(245,192,246));mic.setBackground(bg);mic.setElevation(dp(5));
        FrameLayout.LayoutParams m=new FrameLayout.LayoutParams(dp(62),dp(62),Gravity.RIGHT|Gravity.BOTTOM);
        m.rightMargin=dp(4);m.bottomMargin=dp(2);floatingRoot.addView(mic,m);
        mic.setOnClickListener(v->{
            Intent open=new Intent(OverlayService.this,MainActivity.class);
            open.setAction(MainActivity.ACTION_FLOATING_MIC);
            open.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            try{startActivity(open);}catch(Exception e){android.widget.Toast.makeText(this,"Abrí Kina para activar el microfono",android.widget.Toast.LENGTH_SHORT).show();}
        });
        int width = dp(232), height = dp(266);''')
s=change(s,"wm.updateViewLayout(avatar,params)","wm.updateViewLayout(floatingRoot,params)")
s=change(s,"wm.addView(avatar,params);","wm.addView(floatingRoot,params);")
s=change(s,"if(avatar!=null && wm!=null) { try{wm.removeView(avatar);}catch(Exception ignored){} avatar=null; }","if(floatingRoot!=null && wm!=null) { try{wm.removeView(floatingRoot);}catch(Exception ignored){} floatingRoot=null;avatar=null; }")
overlay.write_text(s,encoding="utf-8")

g=gradle.read_text(encoding="utf-8")
g=change(g,"versionCode 2","versionCode 3")
g=change(g,"versionName '2.0'","versionName '3.0'")
gradle.write_text(g,encoding="utf-8")

b=brain.read_text(encoding="utf-8")
brain.write_text(b.replace("Kina Mobile 2.0","Kina Mobile 3.0"),encoding="utf-8")
print("Aplicadas mejoras de micrófono flotante y voz kawaii a Kina Mobile 3.0")
