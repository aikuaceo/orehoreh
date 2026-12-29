import com.android.apksig.ApkSigner;
import com.android.apksig.ApkVerifier;
import java.io.File;
import java.io.FileInputStream;
import java.security.KeyStore;
import java.security.PrivateKey;
import java.security.cert.X509Certificate;
import java.util.Collections;

/** 앱 파일에 서명하고, 서명이 맞는지 다시 확인한다. java Sign <열쇠.p12> <넣을 것.apk> <나올 것.apk> */
public class Sign {
  public static void main(String[] a) throws Exception {
    char[] pw = System.getenv().getOrDefault("KEEPERS_KEY_PASS", "keepers-test").toCharArray(); KeyStore ks = KeyStore.getInstance("PKCS12"); try (FileInputStream in = new FileInputStream(a[0])) { ks.load(in, pw); }
    String who = ks.aliases().nextElement(); PrivateKey key = (PrivateKey) ks.getKey(who, pw); X509Certificate cert = (X509Certificate) ks.getCertificate(who);
    ApkSigner.SignerConfig c = new ApkSigner.SignerConfig.Builder("test", key, Collections.singletonList(cert)).build();
    new ApkSigner.Builder(Collections.singletonList(c)).setInputApk(new File(a[1])).setOutputApk(new File(a[2])).setMinSdkVersion(26).setV1SigningEnabled(false).setV2SigningEnabled(true).setV3SigningEnabled(true).build().sign();
    ApkVerifier.Result r = new ApkVerifier.Builder(new File(a[2])).setMinCheckedPlatformVersion(26).build().verify();
    System.out.println("서명 " + (r.isVerified() ? "맞음" : "틀림") + " · v2 " + r.isVerifiedUsingV2Scheme() + " · v3 " + r.isVerifiedUsingV3Scheme()); for (Object e : r.getAllErrors()) System.out.println("오류 " + e); if (!r.isVerified()) System.exit(1);
  }
}
