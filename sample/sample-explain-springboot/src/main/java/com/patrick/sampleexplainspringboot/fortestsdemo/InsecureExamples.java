package com.patrick.sampleexplainspringboot.fortestsdemo;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Base64;
import java.util.Map;
import javax.script.ScriptEngine;
import javax.script.ScriptEngineManager;
import javax.script.ScriptException;

public class InsecureExamples {

    public String hardcodedPassword() {
        String password = "P@ssw0rd123";
        return password;
    }

    public Process commandInjection(String userInput) throws IOException {
        return Runtime.getRuntime().exec("sh -c ls " + userInput);
    }

    public String weakMd5(String input) throws NoSuchAlgorithmException {
        MessageDigest digest = MessageDigest.getInstance("MD5");
        byte[] hash = digest.digest(input.getBytes());
        return Base64.getEncoder().encodeToString(hash);
    }

    public Object insecureDeserialize(byte[] data) throws IOException, ClassNotFoundException {
        try (ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(data))) {
            return in.readObject();
        }
    }

    public ResultSet sqlInjection(String username) throws SQLException {
        Connection connection = DriverManager.getConnection("jdbc:h2:mem:test");
        Statement stmt = connection.createStatement();
        return stmt.executeQuery("SELECT * FROM users WHERE name = '" + username + "'");
    }

    public Object insecureEval(String expression) throws ScriptException {
        ScriptEngine engine = new ScriptEngineManager().getEngineByName("JavaScript");
        return engine.eval(expression);
    }

    public String unsafeTemplate(Map<String, String> values) {
        String script = values.get("script");
        return "<script>" + script + "</script>";
    }
}
