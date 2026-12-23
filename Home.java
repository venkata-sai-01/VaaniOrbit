package in.voicepilot.mobile;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.provider.Settings;
import android.widget.*;

public class Home extends Activity {
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        ScrollView scroll = new ScrollView(this);
        LinearLayout panel = new LinearLayout(this);
        panel.setBackgroundColor(0xffeff2ee);
        panel.setOrientation(LinearLayout.VERTICAL);
        int d = (int)getResources().getDisplayMetrics().density;
        panel.setPadding(24*d,60*d,24*d,48*d);
        scroll.addView(panel);
        setContentView(scroll);
        label(panel,"VAANIORBIT    /    05",16);
        label(panel,"What’s next?",36);
        label(panel,"Speak one action at a time. Review it before you tap Run.",20);
        label(panel,"Accessibility lets VaaniOrbit read visible controls and act in other apps until disabled. Your phone’s speech provider may process audio online. Avoid private screens and sensitive text.",16);
        label(panel,"Speech language",16);
        android.widget.RadioGroup langs=new RadioGroup(this);
        String[] codes={"en-IN","te-IN","hi-IN"};
        String[] labels={"English","తెలుగు","हिन्दी"};
        android.content.SharedPreferences prefs=getSharedPreferences("voice",0);
        for(int i=0;i<codes.length;i++){
            final String code=codes[i];
            RadioButton option=new RadioButton(this);
            option.setText(labels[i]);
            option.setChecked(code.equals(prefs.getString("lang","en-IN")));
            option.setOnClickListener(v -> prefs.edit().putString("lang",code).apply());
            langs.addView(option);
        }
        langs.setOrientation(LinearLayout.HORIZONTAL);
        panel.addView(langs);
        Button screen = new Button(this);
        screen.setText("Screen activity · optional");
        screen.setOnClickListener(v -> startActivity(new Intent(this, ScreenLab.class)));
        panel.addView(screen);
        Button settings = new Button(this);
        settings.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff15594e));
        settings.setTextColor(0xffffffff);
        settings.setText("Enable or disable in Accessibility");
        settings.setOnClickListener(v -> startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)));
        panel.addView(settings);
        label(panel,"Choose VaaniOrbit under installed or downloaded apps. Return here and tap the floating Speak button. Hold Speak to move it to the other side.",16);
        label(panel,"Try these commands",22);
        label(panel,"Show controls · Pause controls · Search for BCA jobs in Bengaluru",16);
        label(panel,"Search sends the words you confirm to Google. Show controls displays up to six visible labels for a few seconds. Pause hides Speak until Resume. Disable Accessibility to revoke access.",15);
        label(panel,"వెనక్కి వెళ్ళు  ·  హోమ్  ·  కిందికి స్క్రోల్ చేయి\nवापस जाओ  ·  होम  ·  नीचे स्क्रॉल करो",16);
        label(panel,"AI suggestion: Show my folders · Open Calculator · Go back · Go home · Recent apps · Scroll down · Scroll up · Tap Practice · Type Hello Tirupati",17);
        Button practice = new Button(this);
        practice.setText("Practice");
        practice.setOnClickListener(v -> Toast.makeText(this,"Tap worked",Toast.LENGTH_LONG).show());
        panel.addView(practice);
        EditText field = new EditText(this);
        field.setTextColor(0xff123831);
        field.setHint("Tap here to test dictation");
        panel.addView(field);
        label(panel,"Type replaces the whole focused field. It does not press Send. Confirm only when the intended screen is visible.",16);
    }
    void label(LinearLayout p,String s,int size) {
        TextView v = new TextView(this);
        v.setText(s);
        v.setTextSize(size);
        v.setTextColor(0xff133c46);
        v.setPadding(0,16,0,28);
        p.addView(v);
    }
}
