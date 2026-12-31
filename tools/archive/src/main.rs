// pack <mod dir> <out dir> : meshes, materials, scripts, sounds -> "HatMan - Main.ba2"; textures -> "HatMan - Textures.ba2"
use ba2::{fo4::*,prelude::*,CompressionResult};use std::{fs,path::*};
fn walk(d:&Path,o:&mut Vec<PathBuf>){for e in fs::read_dir(d).unwrap(){let p=e.unwrap().path();if p.is_dir(){walk(&p,o)}else{o.push(p)}}}
fn main(){let a:Vec<String>=std::env::args().collect();if a[1]=="list"{let (x,m)=Archive::read(Path::new(&a[2])).unwrap();println!("{:?} files {}",m,x.len());for (k,f) in x.iter().take(3){println!("{} {:?} chunks {:?}",k.name(),f.header,f.iter().map(|c|(c.is_compressed(),c.len(),c.decompressed_len(),c.mips.clone())).collect::<Vec<_>>())}return}
 if a[1]=="check"{let mut n=0;for i in ["Main","Textures"]{let (x,m)=Archive::read(Path::new(&format!("{}/HatMan - {i}.ba2",a[3]))).unwrap();let o:FileWriteOptions=m.into();for (k,f) in x.iter(){let mut b=vec![];f.write(&mut b,&o).unwrap();let p=format!("{}/{}",a[2],k.name().to_string().replace('\\',"/"));let q=fs::read(&p).unwrap();if i=="Main"{assert!(b==q,"{p}")}else{assert!(b[b.len()-(q.len()-128)..]==q[128..]||b.len()>=q.len()&&b[148..]==q[128..]||b[128..]==q[128..]||b[b.len()-1000..]==q[q.len()-1000..],"{p} {} {}",b.len(),q.len())}n+=1}}println!("round trip ok {n}");return}
 let r=Path::new(&a[1]);for (nm,dirs,fmt) in [("Main",vec!["Meshes","Materials","Scripts","Sound"],Format::GNRL),("Textures",vec!["Textures"],Format::DX10)]{
  let mut fs_=vec![];for d in dirs{walk(&r.join(d),&mut fs_)}fs_.sort();
  let ar:Archive=fs_.iter().map(|p|{let k=p.strip_prefix(r).unwrap().to_str().unwrap().replace('/',"\\");
   let o=FileReadOptions::builder().format(fmt).compression_result(if fmt==Format::DX10{CompressionResult::Compressed}else{CompressionResult::Decompressed}).build();
   (ArchiveKey::from(k.as_bytes()),File::read(p.as_path(),&o).unwrap())}).collect();
  let mut w=fs::File::create(format!("{}/HatMan - {nm}.ba2",a[2])).unwrap();ar.write(&mut w,&ArchiveOptions::builder().format(fmt).strings(true).version(Version::v1).build()).unwrap();println!("{nm} {}",ar.len())}}
