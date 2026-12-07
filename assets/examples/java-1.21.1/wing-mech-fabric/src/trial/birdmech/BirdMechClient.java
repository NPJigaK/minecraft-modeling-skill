package trial.birdmech;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Parrot;

public final class BirdMechClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        EntityRendererRegistry.register(EntityType.PARROT, Renderer::new);
    }

    private static final class Renderer extends MobRenderer<Parrot, BirdMechModel> {
        private static final ResourceLocation TEXTURE =
            ResourceLocation.fromNamespaceAndPath("birdmechtrial", "textures/entity/bird_mech.png");

        private Renderer(EntityRendererProvider.Context context) {
            super(context, new BirdMechModel(), 0.24F);
        }

        @Override
        public ResourceLocation getTextureLocation(Parrot entity) {
            return TEXTURE;
        }
    }
}
