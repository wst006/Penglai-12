import java.lang.classfile.*;
import java.lang.instrument.*;
import java.security.ProtectionDomain;

/** Only suppress window presentation and mouse acquisition in this isolated JVM.
 * Rendering, frame buffers, host inputs, user files and client jars are untouched. */
public final class Offscreen implements ClassFileTransformer {
    public static void premain(String arg, Instrumentation inst) {
        inst.addTransformer(new Offscreen());
    }
    @Override public byte[] transform(ClassLoader loader, String name, Class<?> cls,
                                       ProtectionDomain pd, byte[] bytes) {
        String method = switch (name == null ? "" : name) {
            case "com/mojang/blaze3d/platform/Window" -> "show";
            case "net/minecraft/client/MouseHandler" -> "grabMouse";
            default -> null;
        };
        if (method == null) return null;
        ClassFile cf = ClassFile.of();
        var result = cf.transformClass(cf.parse(bytes),
            ClassTransform.transformingMethods(
                m -> m.methodName().equalsString(method) && m.methodType().equalsString("()V"),
                (b, e) -> {
                    if (e instanceof CodeModel) b.withCode(c -> c.return_());
                    else b.with(e);
                }));
        System.out.println("CAM: hidden " + name + "." + method);
        return result;
    }
}
