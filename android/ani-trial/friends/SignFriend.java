import com.android.apksig.ApkSigner;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyStore;
import java.security.PrivateKey;
import java.security.cert.X509Certificate;
import java.util.Arrays;
import java.util.List;

/** Sign directly from disk so large native payloads fit on low-memory hosts. */
public final class SignFriend {
    public static void main(String[] args) throws Exception {
        Path input=Path.of(args[0]), output=Path.of(args[1]);
        char[] password=Files.readString(Path.of(args[3])).trim().toCharArray();
        KeyStore store=KeyStore.getInstance("PKCS12");
        try (var stream=Files.newInputStream(Path.of(args[2]))) {store.load(stream,password);}
        PrivateKey key=(PrivateKey)store.getKey("selfuse",password);
        Arrays.fill(password,'\0');
        X509Certificate cert=(X509Certificate)store.getCertificate("selfuse");
        var signer=new ApkSigner.SignerConfig.Builder("SELFUSE",key,List.of(cert)).build();
        new ApkSigner.Builder(List.of(signer)).setInputApk(input.toFile())
            .setOutputApk(output.toFile()).setMinSdkVersion(30).setV1SigningEnabled(false)
            .setV2SigningEnabled(true).setV3SigningEnabled(true).setV4SigningEnabled(false).build().sign();
    }
}
