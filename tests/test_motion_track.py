#!/usr/bin/env python3
"""Exercise production motion buffers with scalar poses, without either renderer."""
from pathlib import Path
import platform
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / 'android/src/ti/game/engine'

JAVA = r'''
package ti.game.engine;
import java.nio.file.*;
import java.util.*;
class Sprite { float x,y,rotation; int zIndex; boolean visible; }
public class TrackCheck {
 public static void main(String[] args) throws Exception {
  Sprite s = new Sprite(), g = new Sprite();
  s.x=-2; s.rotation=355; s.zIndex=12;
  MotionTrack m = new MotionTrack(s,10);
  s.x=2; s.rotation=5; s.zIndex=32; m.step(.0625f);
  s.x=6; m.step(.0625f);
  double cut=m.crossing(0,0,1,0,5,0);
  assert cut==31.25 && m.crossing(0,0,-1,0,5,0)<0;
  assert m.crossing(0,6,1,0,5,0)<0 && m.crossing(0,0,1,0,5,40)<0;
  m.split(cut,false);
  s.x=10; m.step(.0625f);
  byte[] data=MotionTrack.encode(m.split(187.5,true));
  double[] p=MotionTrack.decode(data,156);
  assert p.length==20 && p[0]==0 && p[1]==0 && p[3]%360==0 && p[4]==12;
  assert p[5]==31.25 && p[6]==2 && p[9]==32 && p[15]==156.25;
  assert MotionTrack.decode(data,200)==null;
  Files.write(Path.of("java.bin"),data);
  data[16]^=1;
  assert MotionTrack.decode(data,156)==null;
  m.play(g,-1,p);
  m.step(.015625f);
  assert g.visible && g.x==1 && g.zIndex==11 && g.rotation%360==2.5f;
  m.step(.015625f);
  assert g.x==2 && g.zIndex==31;
  m.step(.0625f); m.step(.0625f);
  assert g.x==10 && g.visible;
  m.step(.015625f); assert !g.visible;
  MotionTrack small=new MotionTrack(s,3);
  for(int i=0;i<10;i++) small.step(.0625f);
  assert small.split(625,true)==null;
  small.step(.0625f);
  assert small.split(687.5,true)!=null;
 }
}
'''

APPLE = r'''
#import <Foundation/Foundation.h>
#import <assert.h>
@interface TGSprite : NSObject
@property float x, y, rotation;
@property int zIndex;
@property BOOL visible,carMode;
@property (weak) id scene,collisionGroup,attachTarget;
@end
@implementation TGSprite
@end
TRACK_BODY
@interface Scene : NSObject
@property TGMotionTrack *motionTrack;
@property id motion;
@end
@implementation Scene { NSObject *_sprites; }
- (instancetype)init { if ((self=[super init])) _sprites=[NSObject new]; return self; }
TRACK_METHODS
@end
int main() { @autoreleasepool {
 Scene *scene=[Scene new];
 TGSprite *s=[TGSprite new], *g=[TGSprite new];
 s.scene=scene; g.scene=scene;
 s.x=-2; s.rotation=355; s.zIndex=12;
 assert([scene beginMotionTrack:s capacity:10]);
 TGMotionTrack *track=scene.motionTrack;
 s.x=2; s.rotation=5; s.zIndex=32; [track step:.0625f];
 s.x=6; [track step:.0625f];
 double cut=[scene motionCrossing:0 y:0 dx:1 dy:0 radius:5 since:0];
 assert(cut==31.25 && [scene motionCrossing:0 y:0 dx:-1 dy:0 radius:5 since:0]<0);
 assert([scene motionCrossing:0 y:6 dx:1 dy:0 radius:5 since:0]<0);
 [scene splitMotionTrack:cut keep:NO];
 s.x=10; [track step:.0625f];
 NSString *archive=[scene splitMotionTrack:187.5 keep:YES];
 NSData *java=[NSData dataWithContentsOfFile:@"java.bin"];
 assert([archive isEqualToString:[java base64EncodedStringWithOptions:0]]);
 assert(![scene playMotionTrack:g offset:-1 encoded:archive duration:200]);
 assert([scene playMotionTrack:g offset:-1 encoded:archive duration:156]);
 [track step:.015625f];
 assert(g.visible && g.x==1 && g.zIndex==11 && fmod(g.rotation,360)==2.5);
 [track step:.015625f]; assert(g.x==2 && g.zIndex==31);
 [track step:.0625f]; [track step:.0625f]; assert(g.visible && g.x==10);
 [track step:.015625f]; assert(!g.visible);
 [scene endMotionTrack];
 assert(!scene.motionTrack);
} return 0; }
'''

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args):
            subprocess.run(args, cwd=tmp, check=True)
        Path(tmp, 'TrackCheck.java').write_text(JAVA)
        run('javac', '-d', tmp, ENGINE / 'MotionTrack.java', 'TrackCheck.java')
        run('java', '-ea', '-cp', tmp, 'ti.game.engine.TrackCheck')
        print('Java motion track passed')
        if platform.system() == 'Darwin':
            scene = (ROOT / 'ios/Classes/TGScene.m').read_text()
            body = scene[scene.index('// TGM2:'):scene.index('@interface TGScene ()')]
            methods = scene[scene.index('- (BOOL)beginMotionTrack:'):scene.index('- (BOOL)startMotionCapture:')]
            Path(tmp, 'TrackCheck.m').write_text(APPLE.replace('TRACK_BODY', body).replace('TRACK_METHODS', methods))
            run('clang', '-fobjc-arc', '-framework', 'Foundation', 'TrackCheck.m', '-o', 'apple')
            run('./apple')
            print('Apple motion track and cross-platform archive passed')
