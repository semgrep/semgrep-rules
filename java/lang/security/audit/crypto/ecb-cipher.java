import java.security.GeneralSecurityException;
import javax.crypto.Cipher;

class ECBCipher {

  public void ecbCipher() throws GeneralSecurityException {
    // ruleid: ecb-cipher
    Cipher c = Cipher.getInstance("AES/ECB/NoPadding");
  }

  public void noEcbCipher() throws GeneralSecurityException {
    // ok: ecb-cipher
    Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
  }

  public void transformations(String ECBMode, Cipher existing) throws GeneralSecurityException {
    String algo = "AES/ECB/NoPadding";
    // ruleid: ecb-cipher
    Cipher viaLocal = Cipher.getInstance(algo);
    final String mode = "ECB";
    // ruleid: ecb-cipher
    Cipher viaExpression = Cipher.getInstance("AES/" + mode + "/PKCS5Padding");
    // ruleid: ecb-cipher
    Cipher viaInstance = existing.getInstance("Blowfish/ECB/PKCS5Padding");
    // ruleid: ecb-cipher
    Cipher inherited = javax.crypto.NullCipher.getInstance("AES/ECB/PKCS5Padding");
    // ruleid: ecb-cipher
    Cipher mixedCase = Cipher.getInstance("aes / eCb / NoPadding");
    // ruleid: ecb-cipher
    Cipher keySizeSpecific = Cipher.getInstance("AES_128/ECB/NoPadding");

    algo = "AES/GCM/NoPadding";
    // ok: ecb-cipher
    Cipher reassigned = Cipher.getInstance(algo);
    // ok: ecb-cipher
    Cipher unknown = Cipher.getInstance(ECBMode);
    // ok: ecb-cipher
    Cipher wrongComponent = Cipher.getInstance("AES/CBC/ECBPadding");
  }

  interface CipherFactory {
    Cipher getInstance(String name);
  }

  public void providerDefaults(CipherFactory factory, Cipher existing) throws GeneralSecurityException {
    // ruleid: ecb-cipher
    Cipher aes = Cipher.getInstance("AES");
    // ruleid: ecb-cipher
    javax.crypto.Cipher qualified = javax.crypto.Cipher.getInstance("aEs");
    final String desEde = "DESede";
    // ruleid: ecb-cipher
    Cipher tripleDes = Cipher.getInstance(desEde);
    // ruleid: ecb-cipher
    Cipher tripleDesAlias = Cipher.getInstance("TripleDES");
    // ruleid: ecb-cipher
    Cipher des = Cipher.getInstance("DES");
    // ruleid: ecb-cipher
    Cipher blowfish = Cipher.getInstance("Blowfish");
    // ruleid: ecb-cipher
    Cipher rc2 = existing.getInstance("RC2");

    // ok: ecb-cipher
    Cipher stream = Cipher.getInstance("ChaCha20");
    // ok: ecb-cipher
    Cipher keyWrap = Cipher.getInstance("AESWrap");
    // ok: ecb-cipher
    Cipher unrelatedFactory = factory.getInstance("AES");
  }

  public void publicKeyCiphers() throws GeneralSecurityException {
    // ok: ecb-cipher
    Cipher oaep = Cipher.getInstance("RSA/ECB/OAEPPadding");
    final String rsa = " rsa / ecb / OAEPWithSHA-256AndMGF1Padding ";
    // ok: ecb-cipher
    Cipher rsaConstant = Cipher.getInstance(rsa);
    // RSA padding safety is a separate check.
    // ok: ecb-cipher
    Cipher rawRsa = Cipher.getInstance("RSA/ECB/NoPadding");
    // ok: ecb-cipher
    Cipher elGamal = Cipher.getInstance("ElGamal/ECB/PKCS1Padding");
  }
}

class UnrelatedApi {
  static class Cipher {
    static Cipher getInstance(String name) {
      return new Cipher();
    }
  }

  void select() {
    // ok: ecb-cipher
    Cipher ownType = UnrelatedApi.Cipher.getInstance("AES");
  }
}
