package in.voicepilot.mobile;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.speech.RecognizerIntent;
import java.util.List;

public class Listen extends Activity {
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        if (b != null) return;
        Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, getSharedPreferences("voice",0).getString("lang","en-IN"));
        i.putExtra(RecognizerIntent.EXTRA_PROMPT, "Try Go home or Open Calculator");
        try { startActivityForResult(i,1); }
        catch (RuntimeException e) {
            android.widget.Toast.makeText(this,"Install or enable a speech recognition provider",1).show();
            finish();
        }
    }
    @Override protected void onActivityResult(int id,int result,Intent data) {
        super.onActivityResult(id,result,data);
        if (id==1 && result==RESULT_OK && data!=null && Pilot.active!=null) {
            List<String> words = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if (words!=null && !words.isEmpty()) Pilot.active.preview(words.get(0));
        }
        finish();
    }
}
