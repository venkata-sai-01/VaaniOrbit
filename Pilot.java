package in.voicepilot.mobile;

import android.accessibilityservice.AccessibilityService;
import android.app.KeyguardManager;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.graphics.PixelFormat;
import android.os.*;
import android.view.*;
import android.view.accessibility.*;
import android.widget.*;
import java.util.*;
import static android.view.accessibility.AccessibilityNodeInfo.*;

public class Pilot extends AccessibilityService {
    static Pilot active;
    private final Handler timer = new Handler(Looper.getMainLooper());
    private LinearLayout panel;
    private WindowManager wm;
    private WindowManager.LayoutParams layout;
    private int origin;
    private boolean unlocked() {
        return !getSystemService(KeyguardManager.class).isDeviceLocked();
    }
    @Override protected void onServiceConnected() {
        if (panel!=null) return;
        wm = getSystemService(WindowManager.class);
        panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setBackgroundColor(0xff113c39);
        panel.setPadding(10,8,10,8);
        layout = new WindowManager.LayoutParams(-2,-2,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,PixelFormat.TRANSLUCENT);
        layout.gravity = Gravity.END | Gravity.CENTER_VERTICAL;
        wm.addView(panel, layout);
        active=this;
        reset();
    }
    private Button button(String label,Runnable action) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextColor(0xff123831);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(
            label.equals("Cancel") ? 0xffffe6de : 0xffc5fb89));
        b.setOnClickListener(v -> action.run());
        panel.addView(b);
        return b;
    }
    private void reset() {
        timer.removeCallbacksAndMessages(null);
        panel.removeAllViews();
        button("Speak", () -> {
            if (!unlocked()) return;
            AccessibilityNodeInfo root=getRootInActiveWindow();
            origin=root==null ? -1 : root.getWindowId();
            try { startActivity(new Intent(this,Listen.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
            catch (RuntimeException e) { message("Could not start voice input"); }
        }).setOnLongClickListener(v -> {
            layout.gravity ^= Gravity.LEFT ^ Gravity.RIGHT;
            wm.updateViewLayout(panel,layout);
            return true;
        });
    }
    private void pauseControls(){
        timer.removeCallbacksAndMessages(null);
        panel.removeAllViews();
        button("Resume",this::reset);
    }
    private boolean controls(AccessibilityNodeInfo root){
        LinkedHashSet<String> labels=new LinkedHashSet<>();
        ArrayDeque<AccessibilityNodeInfo> work=new ArrayDeque<>();
        work.add(root);
        int budget=300;
        while(!work.isEmpty() && --budget>0 && labels.size()<6){
            AccessibilityNodeInfo n=work.remove();
            if(n.isPassword() || n.isEditable())continue;
            if(n.isVisibleToUser() && n.isClickable() && n.isEnabled()){
                CharSequence label=n.getContentDescription();
                if(label==null)label=n.getText();
                if(label!=null && label.length()>0 && label.length()<=32)labels.add(label.toString());
            }
            for(int i=0;i<n.getChildCount();i++){
                AccessibilityNodeInfo child=n.getChild(i);
                if(child!=null)work.add(child);
            }
        }
        if(labels.isEmpty())return false;
        panel.removeAllViews();
        TextView t=new TextView(this);
        t.setTextColor(0xffffffff);
        t.setMaxWidth((int)(215*getResources().getDisplayMetrics().density));
        t.setTextSize(16);
        t.setPadding(18,16,18,18);
        t.setText("Visible controls\n"+String.join("\n",labels));
        panel.addView(t);
        button("Close",this::reset);
        timer.postDelayed(this::reset,9500);
        return true;
    }
    void preview(String input) {
        String suggestion=Command.parse(input)==null ? Offline.suggest(input) : null;
        Command c=Command.parse(suggestion==null ? input : suggestion);
        if(c!=null && c.verb.equals("pause")){pauseControls();return;}
        if (c==null || !unlocked()) { message("No supported command"); return; }
        panel.removeAllViews();
        TextView text=new TextView(this);
        text.setMaxWidth((int)(230*getResources().getDisplayMetrics().density));
        text.setTextColor(0xffffffff);
        text.setPadding(22,20,22,20);
        text.setTextSize(17);
        text.setText(c.verb.equals("search") ? "Send search to Google · "+c.value : suggestion!=null ? "AI suggestion · "+suggestion : c.verb.equals("type") ? "Replace field with "+c.value : input);
        panel.addView(text);
        button("Run", () -> {
            reset();
            try {
                if (!unlocked() || !perform(c)) message("Action unavailable or ambiguous. Check the screen and try again.");
            } catch (RuntimeException e) { message("Android declined the action"); }
        });
        button("Cancel",this::reset);
        timer.postDelayed(this::reset,15000);
    }
    private boolean perform(Command c) {
        switch(c.verb) {
            case "search":
                android.net.Uri uri=android.net.Uri.parse("https://www.google.com/search").buildUpon().appendQueryParameter("q",c.value).build();
                startActivity(new Intent(Intent.ACTION_VIEW,uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
                return true;
            case "back": return performGlobalAction(GLOBAL_ACTION_BACK);
            case "home": return performGlobalAction(GLOBAL_ACTION_HOME);
            case "recent apps": return performGlobalAction(GLOBAL_ACTION_RECENTS);
            case "open":
                Intent launcher=new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
                ResolveInfo found=null;
                for (ResolveInfo item:getPackageManager().queryIntentActivities(launcher,0)) {
                    if (!Command.matches(item.loadLabel(getPackageManager()),c.value)) continue;
                    if (found!=null) return false;
                    found=item;
                }
                if (found==null) return false;
                startActivity(launcher.setClassName(found.activityInfo.packageName,found.activityInfo.name)
                        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
                return true;
        }
        AccessibilityNodeInfo root=getRootInActiveWindow();
        if (root==null || root.getWindowId()!=origin) return false;
        if(c.verb.equals("controls"))return controls(root);
        if (c.verb.equals("type")) {
            AccessibilityNodeInfo field=root.findFocus(FOCUS_INPUT);
            if (field==null || !field.isEditable() || !field.isEnabled() ||
                    !field.isVisibleToUser() || field.isPassword()) return false;
            Bundle args=new Bundle();
            args.putCharSequence(ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,c.value);
            return field.performAction(ACTION_SET_TEXT,args);
        }
        boolean tap=c.verb.equals("tap");
        ArrayDeque<AccessibilityNodeInfo> queue=new ArrayDeque<>();
        queue.add(root);
        AccessibilityNodeInfo target=null;
        int budget=500;
        while (!queue.isEmpty()) {
            if (--budget<0) return false;
            AccessibilityNodeInfo n=queue.remove();
            if (n.isVisibleToUser() && n.isEnabled() && !n.isPassword()) {
                boolean match=tap ? n.isClickable() && (Command.matches(n.getText(),c.value)
                        || Command.matches(n.getContentDescription(),c.value)) : n.isScrollable();
                if (match) {
                    if (target!=null) return false;
                    target=n;
                }
            }
            for (int i=0;i<n.getChildCount();i++) {
                AccessibilityNodeInfo child=n.getChild(i);
                if (child!=null) queue.add(child);
            }
        }
        return target!=null && target.performAction(tap ? ACTION_CLICK :
                c.verb.equals("scroll down") ? ACTION_SCROLL_FORWARD : ACTION_SCROLL_BACKWARD);
    }
    private void message(String s) { Toast.makeText(this,s,Toast.LENGTH_LONG).show(); }
    @Override public void onAccessibilityEvent(AccessibilityEvent event) {}
    @Override public void onInterrupt() { if (panel!=null) reset(); }
    @Override public void onDestroy() {
        active=null;
        timer.removeCallbacksAndMessages(null);
        if (panel!=null) wm.removeView(panel);
        panel=null;
        super.onDestroy();
    }
}
