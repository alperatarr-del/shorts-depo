# -*- coding: utf-8 -*-
import json
LONG = [
("Soğuk açılış", "13 Nisan 1970. Üç astronot, Dünya'dan üç yüz otuz bin kilometre uzakta, Ay'a doğru gidiyor. Az önce televizyon için canlı yayın yaptılar ama hiçbir kanal bu yayını göstermedi. Uzay yolculuğu artık sıradan sayılıyordu. Kısa bir süre sonra gemide bir patlama sesi duyuldu. Uyarı ışıkları yandı. Ve telsizden tarihe geçecek o cümle geldi: Houston, bir sorunumuz var."),
("Giriş", "Bu, Apollo 13'ün hikâyesi. Ay'a gidip Ay'a hiç ayak basamayan üç adamın, eve dönmek için verdiği dört günlük mücadele."),
("Kadro", "Apollo 13, 11 Nisan 1970'te havalandı. Komutan Jim Lovell'dı. Yanında Fred Haise ve Jack Swigert vardı. Ama Swigert aslında bu uçuşun astronotu değildi. Uçuşa üç gün kala, asıl pilot Ken Mattingly'nin kızamıkçık kapmış olabileceği anlaşıldı. NASA risk almadı ve Mattingly'yi kadrodan çıkardı. Mattingly hiç hastalanmadı. Ama o kararla, bu hikâyenin en önemli adamlarından biri yerde kaldı."),
("Patlama", "Uçuşun elli altıncı saatinde Houston, Swigert'ten oksijen tanklarındaki karıştırıcıları açmasını istedi. Rutin bir işti. Swigert düğmeye bastı. Birkaç saniye sonra gemi sarsıldı. Bir süre sonra Lovell pencereden baktığında uzaya bir gazın püskürdüğünü gördü. Bu, geminin oksijeniydi. İki oksijen tankından biri tamamen boşalmıştı, diğeri hızla eriyordu. Elektriği üreten yakıt hücreleri de birer birer duruyordu. Ay'a iniş o anda iptal edildi. Artık tek soru vardı: Bu üç adam eve canlı dönebilir mi?"),
("Cankurtaran sandalı", "Ana gemi Odyssey ölüyordu. Ama ona bağlı küçük bir araç daha vardı: Ay'a inmek için yapılmış Aquarius. Aquarius iki kişiyi iki gün yaşatmak için tasarlanmıştı. Şimdi üç kişiyi dört gün yaşatması gerekiyordu. Üç astronot, Ay'a inecekleri aracı cankurtaran sandalı olarak kullanmaya başladı. Odyssey'i, dönüşte lazım olacak son pilleri korumak için tamamen kapattılar."),
("Soğuk ve hava", "Isıtıcılar kapatılınca kabin buz gibi oldu. Duvarlarda su damlaları birikti. Astronotlar suyu da kısmak zorundaydı, çünkü su aynı zamanda cihazları soğutuyordu. Sonra daha sinsi bir tehlike ortaya çıktı. Üç kişinin nefesindeki karbondioksit, iki kişilik filtrelerle temizlenemiyordu. Ana gemide yedek filtre vardı ama onlar kareydi. Aquarius'taki yuva ise yuvarlaktı. Houston'daki mühendisler, gemide ne varsa onu masaya döktü: plastik poşetler, bir uçuş kartı, hortumlar ve koli bandı. Bir kutu yaptılar ve telsizden adım adım tarif ettiler. Astronotlar aynısını yaptı ve karbondioksit düşmeye başladı."),
("Ay'ın arkası", "Geri dönmek için Ay'ın etrafından dolanmaları gerekiyordu. Ay'ın arkasındayken telsiz bağlantısı kesildi. O dakikalarda Apollo 13, Dünya'dan dört yüz bin kilometreden fazla uzaklaştı. Hiçbir insan Dünya'dan bu kadar uzağa gitmemişti. Bu rekor bugün hâlâ onlarda. Ay'ın arkasından çıktıklarında motoru yaktılar ve Dünya'ya dönüş yolunu kısalttılar."),
("Hasar", "Dönüşün son saatlerinde patlamanın olduğu servis modülünü geminden ayırdılar. Uzaklaşırken ilk kez ne olduğunu gördüler. Geminin bir yanı tamamen yoktu. Dört metrelik bir panel patlamayla kopup gitmişti. Lovell telsizden, geminin bütün bir yanının eksik olduğunu söyledi. Isı kalkanının zarar görüp görmediğini kimse bilmiyordu. Eğer görmüşse, atmosfere girerken yanacaklardı."),
("Dönüş", "17 Nisan 1970'te Odyssey atmosfere girdi. Bu sırada telsiz bağlantısı her zaman kesilirdi. Ama bu sefer sessizlik beklenenden uzun sürdü. Dört dakika boyunca Houston'da kimse konuşmadı. Sonra Swigert'in sesi geldi. Birkaç dakika sonra üç paraşüt Pasifik'in üzerinde açıldı. Astronotlar USS Iwo Jima gemisine alındı. Dünya, nefesini tutarak izlediği bu dönüşü alkışlarla karşıladı."),
("Neden", "Peki ne olmuştu? Yıllar önce yapılan bir testte oksijen tankının içindeki ısıtıcının güvenlik anahtarları erimiş, kabloların yalıtımı zarar görmüştü. Kimse fark etmedi. Swigert karıştırıcıyı açtığında çıplak kalan kablolar kıvılcım çıkardı. Jim Lovell bir daha uzaya gitmedi ve Ay'a hiç ayak basamadı. NASA bu görevi başarılı bir başarısızlık diye andı. Sence en büyük kahraman kimdi? Uzaydaki üç adam mı, yoksa onları yerden eve getiren insanlar mı? Yorumlara yaz."),
]
SHORTS = [
 dict(key="short1_koli", date="15", band="GERÇEK FOTOĞRAF DOSYASI #17", hook="KOLİ BANDIYLA HAYATTA KALDILAR",
  title="Uzayda Koli Bandıyla Hayatta Kaldılar 🛠️ Apollo 13", altered=False,
  text="Üç astronot, uzayda koli bandı ve plastik poşetle hayatta kaldı. Apollo 13'te karbondioksit yükseliyordu ve kare filtre yuvarlak yuvaya uymuyordu. Dünya'daki mühendisler bir kutu yapıp telsizden tarif etti. Astronotlar aynısını yaptı ve yeniden nefes alabildi."),
 dict(key="short2_mattingly", date="16", band="GERÇEK FOTOĞRAF DOSYASI #18", hook="3 GÜN KALA KADRODAN ÇIKTI",
  title="Uçuşa 3 Gün Kala Kadrodan Çıkarıldı, Hiç Hastalanmadı 🚀 Apollo 13", altered=False,
  text="Uçuşa üç gün kala kadrodan çıkarıldı, çünkü kızamıkçık kapmış olabilirdi. Ken Mattingly hiç hastalanmadı. Apollo 13'te patlama olduğunda Dünya'daydı ve arkadaşlarını eve getirmek için çalıştı. Kadrodan çıkarılmak onu mu kurtardı, yoksa onları mı?"),
 dict(key="short3_rekor", date="17", band="GERÇEK FOTOĞRAF DOSYASI #19", hook="DÜNYA'DAN EN UZAK İNSANLAR",
  title="Dünya'dan En Uzağa Giden İnsanlar Hâlâ Onlar 🌕 Apollo 13", altered=False,
  text="Hiçbir insan Dünya'dan onlardan daha uzağa gitmedi. Apollo 13, Ay'ın arkasından dolanırken dört yüz bin kilometreyi aştı. Bu rekor hâlâ kırılmadı. Ama onlar oraya rekor için değil, eve dönebilmek için gitmişti."),
 dict(key="short4_sessizlik", date="18", band="GERÇEK FOTOĞRAF DOSYASI #20", hook="4 DAKİKA SESSİZLİK",
  title="4 Dakika Boyunca Yaşayıp Yaşamadıklarını Kimse Bilmedi 📻 Apollo 13", altered=False,
  text="Dört dakika boyunca kimse onların yaşayıp yaşamadığını bilmiyordu. Apollo 13 atmosfere girince telsiz sustu. Bu sessizlik her zaman olurdu ama bu sefer beklenenden uzun sürdü. Houston'da kimse konuşmuyordu. Sonra hoparlörden bir ses geldi."),
]
json.dump(dict(long=LONG, shorts=SHORTS), open("senaryo.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
t="\n\n".join(b for _,b in LONG); print("UZUN", len(t))
for s in SHORTS: print(s["key"], len(s["text"]))
