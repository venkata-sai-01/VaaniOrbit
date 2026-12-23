package in.voicepilot.mobile;

import java.util.Locale;

final class Command {
    final String verb, value;
    private Command(String verb, String value) {
        this.verb = verb;
        this.value = value;
    }
    static Command parse(String input) {
        if (input == null || input.length() > 250 || input.matches("(?s).*\\p{Cntrl}.*")) return null;
        String raw = input.trim().replaceFirst("[.।]$", "").trim();
        String key = raw.toLowerCase(Locale.ROOT);
        switch (key) {
            case "show controls": case "list buttons": case "బటన్లు చూపించు": case "बटन दिखाओ":
                return new Command("controls","");
            case "pause controls": case "pause": case "ఆపు": case "रुको":
                return new Command("pause","");
            case "వెనక్కి వెళ్ళు": case "వెనక్కి వెళ్లు": case "వెనక్కి": case "वापस जाओ": case "वापस": return new Command("back","");
            case "హోమ్": case "హోమ్ కి వెళ్ళు": case "होम": case "होम पर जाओ": return new Command("home","");
            case "కిందికి స్క్రోల్ చేయి": case "नीचे स्क्रॉल करो": return new Command("scroll down","");
            case "పైకి స్క్రోల్ చేయి": case "ऊपर स्क्रॉल करो": return new Command("scroll up","");
            case "ఇటీవలి యాప్‌లు": case "हाल के ऐप्स": return new Command("recent apps","");
            case "go back": case "back": return new Command("back", "");
            case "go home": case "home": return new Command("home", "");
            case "recent apps": case "scroll down": case "scroll up":
                return new Command(key, "");
        }
        if(key.startsWith("search for ") && raw.length()>11)return new Command("search",raw.substring(11).trim());
        String[][] prefixes={{"వెతుకు ","search"},{"खोजो ","search"},{"తెరువు ","open"},{"खोलो ","open"},{"నొక్కు ","tap"},{"दबाओ ","tap"},{"రాయి ","type"},{"लिखो ","type"}};
        for(String[] prefix:prefixes) {
            if(raw.startsWith(prefix[0])) return new Command(prefix[1],raw.substring(prefix[0].length()).trim());
        }
        for (String verb : new String[]{"open","tap","type","search"}) {
            if (key.startsWith(verb+" ")) {
                String value = raw.substring(verb.length()+1).trim();
                if (!value.isEmpty()) return new Command(verb, value);
            }
        }
        return null;
    }
    static boolean matches(CharSequence label, String target) {
        return label != null && target.equalsIgnoreCase(label.toString().trim());
    }
}
