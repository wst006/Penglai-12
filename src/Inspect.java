import java.nio.file.*;
import java.util.*;
import java.io.*;
import java.util.zip.*;
import net.minecraft.SharedConstants;
import net.minecraft.server.*;
import net.minecraft.server.packs.repository.*;
import net.minecraft.server.permissions.LevelBasedPermissionSet;
import net.minecraft.commands.Commands;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.chunk.storage.*;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.core.registries.*;
import net.minecraft.nbt.*;
import net.minecraft.util.Util;
import net.minecraft.resources.Identifier;

public class Inspect {
    static String value(BlockState s, Property p){return p.getName(s.getValue(p));}
    public static void main(String[] args) throws Exception {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        if(args.length==0){
            try(PrintWriter w=new PrintWriter("blocks.tsv","UTF-8")){
                for(var block:BuiltInRegistries.BLOCK){
                    var s=block.defaultBlockState();
                    List<String> props=new ArrayList<>();
                    for(var p:s.getProperties()){
                        props.add(p.getName()+"="+value(s,p));
                    }
                    w.println(BuiltInRegistries.BLOCK.getKey(block).getPath()+"\t"+s.getLightEmission()+"\t"+s.getLightDampening()+"\t"+String.join(",",props));
                }
            }
            try(PrintWriter w=new PrintWriter("variants.tsv","UTF-8")){
              for(var block:BuiltInRegistries.BLOCK) for(var state:block.getStateDefinition().getPossibleStates()){
                 List<String> props=new ArrayList<>();
                 for(var p:state.getProperties())props.add(p.getName()+"="+value(state,p));
                 w.println(BuiltInRegistries.BLOCK.getKey(block).getPath()+"\t"+String.join(",",props));
              }
            }
            System.out.println("rocket tracking range = "+net.minecraft.world.entity.EntityTypes.FIREWORK_ROCKET.clientTrackingRange());
            return;
        }
        Path root=Path.of(args[0]).toAbsolutePath();
        try(var access=LevelStorageSource.createDefault(root.getParent()).validateAndCreateAccess(root.getFileName().toString())){
            System.out.println("Save: "+access.fixAndGetSummary().getLevelName());
            var tag=access.getUnfixedDataTagWithFallback();
            var repo=ServerPacksSource.createPackRepository(access);
            var config=new WorldLoader.InitConfig(LevelStorageSource.getPackConfig(tag,repo,false),Commands.CommandSelection.INTEGRATED,LevelBasedPermissionSet.GAMEMASTER);
            WorldStem stem=Util.<WorldStem>blockUntilDone(executor->WorldLoader.load(config,ctx->{
                var ld=LevelStorageSource.getLevelDataAndDimensions(access,tag,ctx.dataConfiguration(),ctx.datapackDimensions().lookupOrThrow(Registries.LEVEL_STEM),ctx.datapackWorldRegistries());
                return new WorldLoader.DataLoadOutput<>(ld.worldDataAndGenSettings(),ld.dimensions().dimensionsRegistryAccess());
            },WorldStem::new,Util.backgroundExecutor(),executor)).get();
            try(stem){
              stem.dataPackResources().updateComponentsAndStaticRegistryTags();
              var fn=stem.dataPackResources().getFunctionLibrary();
              System.out.println("Functions: "+fn.getFunctions().size()+" tick="+fn.getTag(Identifier.parse("minecraft:tick")).isPresent()+" load="+fn.getTag(Identifier.parse("minecraft:load")).isPresent());
              System.out.println("Packs: "+repo.getSelectedIds());
              var registries=stem.registries().compositeAccess();
              var palettes=PalettedContainerFactory.create(registries);
              var height=LevelHeightAccessor.create(-64,384);
              Path region=root.resolve("dimensions/minecraft/overworld/region");
              int count=0; long nonAir=0;
              if(Files.isDirectory(region))
              for(var rf:Files.newDirectoryStream(region,"*.mca")){
                try(RandomAccessFile f=new RandomAccessFile(rf.toFile(),"r")){
                    for(int i=0;i<1024;i++){
                        f.seek(i*4L); int offset=f.readInt()>>>8;
                        if(offset==0)continue;
                        f.seek(offset*4096L);
                        int len=f.readInt();
                        if(f.readByte()!=2)throw new IOException("compression");
                        byte[] bytes=new byte[len-1]; f.readFully(bytes);
                        var nbt=NbtIo.read(new DataInputStream(new InflaterInputStream(new ByteArrayInputStream(bytes))));
                        var c=SerializableChunkData.parse(height,palettes,nbt);
                        if(c==null)throw new IOException("invalid chunk at "+rf+" index "+i);
                        for(var section:c.sectionData()){
                           var sc=section.chunkSection();
                           if(sc==null||sc.hasOnlyAir())continue;
                           for(int y=0;y<16;y++)for(int z=0;z<16;z++)for(int x=0;x<16;x++){
                               if(!sc.getBlockState(x,y,z).isAir())nonAir++;
                           }
                        }
                        count++;
                    }
                }
              }
              System.out.println("Read "+count+" chunks, "+nonAir+" non-air blocks");
            }
        }
    }
}
