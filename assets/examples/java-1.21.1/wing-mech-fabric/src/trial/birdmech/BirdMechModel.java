package trial.birdmech;

import java.util.Map;
import java.util.WeakHashMap;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.animal.Parrot;

final class BirdMechModel extends EntityModel<Parrot> {
    private static final float MODEL_UNIT = 1F / 16F;
    private final Map<Parrot, WingPose> poses = new WeakHashMap<>();
    private float fold;

    BirdMechModel() {
        super(RenderType::entityCutoutNoCull);
    }

    @Override
    public void setupAnim(Parrot entity, float limbSwing, float limbSwingAmount,
                          float ageInTicks, float headYaw, float headPitch) {
        float target = entity.isInSittingPose() ? 1F : 0F;
        WingPose pose = poses.computeIfAbsent(entity, unused -> new WingPose(target, ageInTicks));
        float elapsed = Math.max(0F, ageInTicks - pose.lastAge);
        pose.fold = Mth.approach(pose.fold, target, elapsed / BirdMechMesh.FOLD_TICKS);
        pose.lastAge = ageInTicks;
        fold = pose.fold;
    }

    @Override
    public void renderToBuffer(PoseStack matrices, VertexConsumer vertices, int light, int overlay, int color) {
        matrices.pushPose();
        // LivingEntityRenderer uses a y-down model space and places the floor at y=24/16.
        matrices.translate(0F, 24F * MODEL_UNIT, 0F);
        matrices.scale(1F, -1F, 1F);
        drawPart(BirdMechMesh.BODY, 0F, matrices, vertices, light, overlay, color);
        drawPart(BirdMechMesh.LEFT_WING, BirdMechMesh.LEFT_FOLDED_DEGREES * fold,
                 matrices, vertices, light, overlay, color);
        drawPart(BirdMechMesh.RIGHT_WING, BirdMechMesh.RIGHT_FOLDED_DEGREES * fold,
                 matrices, vertices, light, overlay, color);
        matrices.popPose();
    }

    private static void drawPart(BirdMechMesh.Part part, float angle, PoseStack matrices,
                                 VertexConsumer vertices, int light, int overlay, int color) {
        matrices.pushPose();
        matrices.translate(part.x() * MODEL_UNIT, part.y() * MODEL_UNIT, part.z() * MODEL_UNIT);
        matrices.mulPose(Axis.YP.rotationDegrees(angle));
        PoseStack.Pose pose = matrices.last();
        for (BirdMechMesh.Quad face : part.faces()) {
            for (BirdMechMesh.Point point : face.corners()) {
                vertices.addVertex(pose, point.x() * MODEL_UNIT, point.y() * MODEL_UNIT, point.z() * MODEL_UNIT)
                    .setColor(color)
                    .setUv(point.u(), point.v())
                    .setOverlay(overlay)
                    .setLight(light)
                    .setNormal(pose, face.nx(), face.ny(), face.nz());
            }
        }
        matrices.popPose();
    }

    private static final class WingPose {
        private float fold;
        private float lastAge;

        private WingPose(float fold, float lastAge) {
            this.fold = fold;
            this.lastAge = lastAge;
        }
    }
}
