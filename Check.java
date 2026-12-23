package in.voicepilot.mobile;
public class Check {
    static int count;
    static void check(boolean b) {
        if (!b) throw new AssertionError("Test "+(count+1));
        count++;
    }
    public static void main(String[] args) {
        for (String s:new String[]{"home","back","recent apps","scroll up","scroll down"})
            check(Command.parse(s).verb.equals(s));
        check(Command.parse(" Go Home ").verb.equals("home"));
        check(Command.parse("GO BACK").verb.equals("back"));
        check(Command.parse("Open   Google Maps").value.equals("Google Maps"));
        check(Command.parse("Tap Practice").verb.equals("tap"));
        check(Command.parse("Type Hi Venkat").value.equals("Hi Venkat"));
        for (String s:new String[]{null,"","  ","open","tap  ","type","go home and tap","send message","type a\nb","a".repeat(251)})
            check(Command.parse(s)==null);
        check(Command.matches(" Practice ","practice"));
        check(!Command.matches("Practice now","practice"));
        check(!Command.matches(null,"practice"));
        check(Command.parse("వెనక్కి వెళ్ళు").verb.equals("back"));
        check(Command.parse("హోమ్").verb.equals("home"));
        check(Command.parse("वापस जाओ।").verb.equals("back"));
        check(Command.parse("नीचे स्क्रॉल करो").verb.equals("scroll down"));
        check(Command.parse("రాయి హలో").value.equals("హలో"));
        check(Command.parse("लिखो नमस्ते").value.equals("नमस्ते"));
        check(Command.parse("खोलो Maps").verb.equals("open"));
        check(Command.parse("నొక్కు Practice").verb.equals("tap"));
        check("Open Calculator".equals(Offline.suggest("can we do some maths")));
        check("Open Files".equals(Offline.suggest("show my folders")));
        check(Offline.suggest("delete files")==null);
        check(Offline.suggest("bring up")==null);
        check(Offline.suggest("files and maths")==null);
        check(Command.parse("Show controls").verb.equals("controls"));
        check(Command.parse("బటన్లు చూపించు").verb.equals("controls"));
        check(Command.parse("बटन दिखाओ").verb.equals("controls"));
        check(Command.parse("Pause controls").verb.equals("pause"));
        check(Command.parse("Search for BCA & Python").value.equals("BCA & Python"));
        check(Command.parse("వెతుకు ఉద్యోగాలు").verb.equals("search"));
        check(Command.parse("खोजो नौकरी").verb.equals("search"));
        check(Command.parse("search")==null);
        System.out.println(count+" checks passed");
    }
}
