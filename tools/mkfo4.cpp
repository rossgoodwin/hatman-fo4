// Plain-text scene -> Fallout 4 NIF (user version 12, stream 130). Block values follow vanilla FO4 statics.
#include "NifFile.hpp"
#include "bhk.hpp"
#include <iostream>
#include <fstream>
#include <map>
using namespace nifly;using namespace std;
static string rs(istream&f){string s;f>>ws;getline(f,s,'|');return s;}
int main(int c,char**v){
 ifstream f(v[1]);NifFile nif;nif.Create(NiVersion::getFO4());auto&h=nif.GetHeader();string cmd;h.ReplaceBlock(0,make_unique<NiNode>());
 auto root=[&]{return h.GetBlock<NiNode>(0u);};root()->flags=0xE;map<string,uint32_t> node;
 while(f>>cmd){
  if(cmd=="root"){root()->name.get()=rs(f);int b;f>>b;if(b){auto x=make_unique<BSXFlags>();x->name.get()="BSX";x->integerData=b;auto id=h.AddBlock(move(x));root()->extraDataRefs.AddBlockRef(id);}}
  else if(cmd=="bone"){string n=rs(f);auto b=make_unique<NiNode>();b->name.get()=n;b->flags=0xE;auto&t=b->transform.translation;f>>t.x>>t.y>>t.z;auto id=h.AddBlock(move(b));root()->childRefs.AddBlockRef(id);node[n]=id;}
  else if(cmd=="col"){string p=rs(f);ifstream q(p,ios::binary);string d((istreambuf_iterator<char>(q)),{});auto s=make_unique<bhkPhysicsSystem>();s->data.resize(d.size());for(size_t i=0;i<d.size();i++)s->data[i]=d[i];auto sid=h.AddBlock(move(s));auto o=make_unique<bhkNPCollisionObject>();o->flags=128;o->targetRef.index=0;o->bodyRef.index=sid;o->bodyID=0;auto id=h.AddBlock(move(o));root()->collisionRef.index=id;}
  else if(cmd=="shape"){
   string n=rs(f),kind=rs(f),mat=rs(f),d=rs(f),nn=rs(f),sp=rs(f);uint32_t f1,f2;int af,ath;float smooth,spec,er,eg,eb,ea,em,soft,scr;f>>hex>>f1>>f2>>dec>>af>>ath>>smooth>>spec>>er>>eg>>eb>>ea>>em>>soft>>scr;int nv,nt,hasc,skin;f>>nv>>nt>>hasc>>skin;
   vector<Vector3>P(nv),N(nv);vector<Vector2>U(nv);vector<Color4>C(nv);vector<Triangle>T(nt);
   for(int i=0;i<nv;i++){f>>P[i].x>>P[i].y>>P[i].z>>N[i].x>>N[i].y>>N[i].z>>U[i].u>>U[i].v;if(hasc)f>>C[i].r>>C[i].g>>C[i].b>>C[i].a;}for(auto&t:T)f>>t.p1>>t.p2>>t.p3;
   NiShape*s;uint32_t sid;
   if(skin){s=nif.CreateShapeFromData(n,&P,&T,&U,&N);sid=nif.GetBlockID(s);}
   else{auto b=make_unique<BSTriShape>();b->Create(h.GetVersion(),&P,&T,&U,&N);b->SetSkinned(false);b->name.get()=n;auto ts=make_unique<BSShaderTextureSet>(h.GetVersion());auto tid=h.AddBlock(move(ts));auto sh=make_unique<BSLightingShaderProperty>(h.GetVersion());sh->TextureSetRef()->index=tid;auto shid=h.AddBlock(move(sh));b->ShaderPropertyRef()->index=shid;sid=h.AddBlock(move(b));root()->childRefs.AddBlockRef(sid);s=h.GetBlock<NiShape>(sid);}
   s->flags=0xE;if(hasc)nif.SetColorsForShape(s,C);nif.CalcTangentsForShape(s);
   uint32_t old=s->ShaderPropertyRef()->index;
   if(kind=="lit"){auto sh=h.GetBlock<BSLightingShaderProperty>(old);sh->name.get()=mat;sh->shaderFlags1=f1;sh->shaderFlags2=f2;sh->bslspShaderType=0;sh->glossiness=smooth;sh->specularStrength=spec;sh->fresnelPower=5;sh->emissiveColor=Vector3(er,eg,eb);sh->emissiveMultiple=em;sh->wetnessSpecScale=-1;sh->wetnessSpecPower=-1;sh->wetnessMinVar=-1;sh->wetnessEnvmapScale=-1;sh->wetnessFresnelPower=-1;sh->wetnessMetalness=-1;auto ts=h.GetBlock(sh->TextureSetRef());ts->textures.resize(10);ts->textures[0].get()=d;ts->textures[1].get()=nn;ts->textures[7].get()=sp;}
   else{uint32_t tid=h.GetBlock<BSLightingShaderProperty>(old)->TextureSetRef()->index;auto e=make_unique<BSEffectShaderProperty>();e->shaderFlags1=f1;e->shaderFlags2=f2;e->uvScale=Vector2(1,1);e->sourceTexture.get()=d;e->textureClampMode=0xFF03;e->falloffStartAngle=1;e->falloffStopAngle=1;e->falloffStartOpacity=1;e->falloffStopOpacity=1;e->baseColor=Color4(er,eg,eb,ea);e->baseColorScale=em;e->softFalloffDepth=soft;h.ReplaceBlock(old,move(e));
    if(scr!=0){ // endless V scroll, wired the way vanilla terminal vents are
     auto dt=make_unique<NiFloatData>();dt->data.SetInterpolationType(LINEAR_KEY);for(int k=0;k<2;k++){NiAnimationKey<float>q;q.type=LINEAR_KEY;q.time=k*fabs(scr);q.value=k?(scr>0?1.f:-1.f):0.f;dt->data.AddKey(q);}auto did=h.AddBlock(move(dt));auto ip=make_unique<NiFloatInterpolator>();ip->floatValue=0;ip->dataRef.index=did;auto iid=h.AddBlock(move(ip));auto ct=make_unique<BSEffectShaderPropertyFloatController>();ct->flags=72;ct->frequency=1;ct->phase=0;ct->startTime=0;ct->stopTime=fabs(scr);ct->targetRef.index=old;ct->interpolatorRef.index=iid;ct->typeOfControlledVariable=8;auto cid=h.AddBlock(move(ct));h.GetBlock<BSEffectShaderProperty>(old)->controllerRef.index=cid;}
    h.DeleteBlock(tid);s=nullptr;for(auto x:nif.GetShapes())if(x->name.get()==n)s=x;sid=nif.GetBlockID(s);}
   if(af){auto a=make_unique<NiAlphaProperty>();a->flags=af;a->threshold=ath;auto id=h.AddBlock(move(a));h.GetBlock<NiShape>(sid)->AlphaPropertyRef()->index=id;}
   if(skin){string bn=rs(f);MatTransform m;for(int i=0;i<3;i++)for(int j=0;j<3;j++)f>>m.rotation[i][j];f>>m.translation.x>>m.translation.y>>m.translation.z;s=h.GetBlock<NiShape>(sid);nif.CreateSkinning(s);vector<int> ids{(int)node.at(bn)};nif.SetShapeBoneIDList(s,ids);nif.SetShapeTransformSkinToBone(s,0,m);unordered_map<uint16_t,float> W;vector<uint8_t>bi{0};vector<float>bw{1.f};for(int i=0;i<nv;i++){W[i]=1;nif.SetShapeVertWeights(n,i,bi,bw);}nif.SetShapeBoneWeights(n,0,W);BoundingSphere bs;bs.radius=30;nif.SetShapeBoneBounds(n,0,bs);
     NifSegmentationInfo inf;NifSegmentInfo sg;sg.partID=0;inf.segs.push_back(sg);vector<int> pt(nt,0);nif.SetShapeSegments(s,inf,pt);}
   h.GetBlock<NiShape>(sid)->UpdateBounds();
  } else{cerr<<"bad "<<cmd<<"\n";return 1;}
 }
 int r=nif.Save(v[2]);cout<<v[2]<<" save="<<r<<" blocks="<<h.GetNumBlocks()<<"\n";return r;}
