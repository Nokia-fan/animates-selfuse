    // Compiled only into the disposable LDPlayer QA APK.
    private static void reserveModelRequest(String endpoint, JSONObject payload) throws Exception {
        if (!"https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions".equals(endpoint)) {
            throw new IOException("Unexpected QA endpoint");
        }
        HttpURLConnection guard = (HttpURLConnection) new URL("http://127.0.0.1:28763/reserve").openConnection();
        try {
            guard.setInstanceFollowRedirects(false);
            guard.setRequestMethod("POST");
            guard.setDoOutput(true);
            guard.setUseCaches(false);
            guard.setConnectTimeout(1500);
            guard.setReadTimeout(1500);
            guard.setRequestProperty("X-Ani-QA", "model-budget-v1");
            byte[] encoded = payload.toString().getBytes(StandardCharsets.UTF_8);
            guard.setFixedLengthStreamingMode(encoded.length);
            try (OutputStream out = guard.getOutputStream()) {
                out.write(encoded);
            }
            if (guard.getResponseCode() != 204) {
                throw new IOException("QA reservation declined");
            }
        } finally {
            guard.disconnect();
        }
    }
