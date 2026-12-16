"""Exact pure-Python 3.13 Kakuro solver for Kakuro Blitz batch input files."""
import os
from struct import iter_unpack
from zlib import decompress

CLUE_CACHE = {}


def _clue(clue):
    d, a = clue.split(b'\\')
    info = (LOOKUP[int(d or 0)], LOOKUP[int(a or 0)])
    CLUE_CACHE[clue] = info
    return info


# One little-endian 16-bit value per 9-bit domain. For lengths 4..9,
# rows in (length, sum) order identify the combinations intersecting
# that domain (one bit per digit set, ordered by increasing mask).
# The last 15 rows map a domain to the distinct partners for sums 3..17.
_ROWS = iter_unpack('<512H', decompress(bytes.fromhex("""
78daed5d0b9c13d5b9ffbe64934196dde18a0a7565d796aaada8784541e5b1b6d55aaba8d75aeb15756dd56aa5ba5e51
d7ba40e8d3be7cd45a6a7d615b1f55ab78ad8a5784d8275a4b51abe015975851b1e212af08c1cd26b9ff3939334c4e32
99cd0e4bdccdd9ffeffc0e876fcf7cf9e6cbf73f279399ff12715990b66bbbb6d78cddeff7f57c3d5fcf1f4af3c30221
d9b3ecc37d1c8794be5268ffdabff65f4dff0645d1226816c2b2b7c1b2f7b287e47cc3c3ee37ae53fcab8828bd8aa8e2
bf52e8f875fcb51d7f338da5161a8566a15ef64db28fa059f6d1726ccade4614f35bcad80dd97bd98749ff4d1efe1ba4
ff168ff98dd2bf97dd6f3c5289bf49e97755e257b19b12bf8ad14aaf628c12bfda8f55e257d1acc45f2974fe6b3dffd3
e9306aa57dd02cec8a360d6db21c0f877d0afa0972dc227b1b61b429aef9a3656fcfaf9776aff92370fc692efb58e9df
4623ecad65e69bb2efaf7da48c7fb247fcbbcbf85b3de68f92f14df688bf49dabde6ef21e36ff588bf59c6ef353fe878
4f25ff8728f1efabe45fc53825ff93957ebc927f15fb29f99fa6c47f80927f151394be52fb814afed5f80f57f2af62a2
927fb59fa2e45fc55425ff6afcd395fc6f6f10f5d08b94a3fdd1326877519652e817a1593896d29440df2ec749a51f05
fb6af4ad72bc18cd9a1f97e399727e4c8e55ec017f5de8a749ffcb30ceb9e6b7a1959bdf22edb6ffb8d2fbcd3f0bf16f
467fa1f4ffa68cdf8e6f165e7fae4cfcb3614fb98e9f92cd46a79cefe57f0efc597ee74aff5919bf8d98d2ab086a9f2f
f37fbf47fe9f91f94b7ac4ff5399ffb847fed7c8f95eb845e67fa947fe13b27961a1b4c73df2ef37ff5599ff6e8ffc6f
90f9f38a7f93cc7fce23ff6939df0bbd32ff198ffc0f3488dee12f708e1fa72ca7d1ff8c32bc1a3dce1f5bd88793dc61
8d393f5e8c96728d8fa16e9e891e518af95d989fb02c727e3be6c7e4ef9642236de436f4c8bb18239f62beed7f829c6f
fb53fb132829e6dbfe12727e5ffd5f4cbd3c1b7d8f8c7f335e7fca35bf43361b29d96c7c03bfdfe98a3f8371ce353f26
9b17e6c1af65cfcaf8ed797d9d8fbacedb95797d9d3f9fdfe17f58f967997f96f997f6bb71fe5265f2ff3477f31acec7
2ef2cf32ff1249205706d7f046f1fbcb58e69f65fea57d919cef95ff95b0bbfd2564ebabff77b9973759f997f16fe64c
417ed57cabe30ff0fb6957fc19ce94f5a7222be3b6fb1d0da2b7a20b2259e38be18cb1dac819e37983118fe48c583867
5898184a4717a3efc038857e4a386dc48d6df61975ddd1047eff0c236324306e8f248d9c35dfc8db63d15c54f4f658e9
afa18dd1dbe03f81e359f3916fe13f278f1f0fe5a2963f678cde3d5e599714feadb9564b4aff0ea47f2fbc4b5ba35be0
7f33e2b7e24b733a3f5f1e7f13e2b7fe3f25e34f23fe9ccb7fa62e13b57e3f0388ff89e42af28fba8f66e1df3e1e7252
e03f1792f3edb1dad7e5a205fe2af44fc65bc60203f93764fe8d0df9fc4afb44236d88fc1b32ff46bac03ec3e816e7dd
c9bf9134cae5bb28ffc646e336f8b7f3b708f3e3aed71797cd6bbc12bf6fcf15f997fefb8a778dadc616f8df6cc8fc1b
e902fb268c5332f652763bef4efe2b4456225725109d63dc5497359e0b6d36d644adfa6f379644acf7794e447a35771b
0b31ee0a674ad6e7a4d0e5c6b268d6488552d67bcd680dc78c72f5aa8e8fae3bcf48d4e58cd5a8b244d4e28ff682f7ef
4ad473b9faee887608bfa968de7fcc7967f50d57d01ca307f17f10ca1869ccefe4989176c50f3e17fe32e14cc9fa9c17
9a67a082ad3acdfb0fc78cb2f5aaf4b1ba9855c362ae981f891965eb5919c7a231676e7fe29f6fbc6edc84f7df73a880
3518df87fa5962e46317f9477d2f44df25eb5badcf47513dcb303f25aac3bf5ed5f17263bd38ee6acc2f55bf7ef56dfb
b5fb4ab1d5e8357af0fa3f407c6957dc76f3abef6ad76ff0fa3fb1f1de9d7accbd2297998b1a72e68a505763b23e6776
1b193369e6cc05b4aa71d94e5973712465c6614f84128d39d831d7b4d0149e692ea94f9bad46cc8c639c08274cb77d21
c6718c91f392f6b3eb66376e68489be7453acc248e9f8ce61a2dbfc8b2f09faa4b35e6f0ff29f8b77abcc71bc54c39bf
d3e834d300def7a6fbfffbdacf1936a7318bf8e636cc15c7cf0ccf88f8328065cf0ecb0abbf06db5e1b97cfc12b1fa98
8827664afff5b2d9f019c746c4447cb18658fef88d323e1b23728d8eef1276dbafe3bf42cc379f35ef357bcc3bcdcde6
228c57985de2bc779b32ffe62a739989fc9ba97cfe00f7fc9bcd35e6129c7fcb56cabe1063db56cabecedc646ec0fcf5
38bec8bbd25240ced5ab484be4fa895e200bd8f956fbac446e8882e8bae871fc8a312ef23bacbd39e382504ff4a270d6
9805f6c34a6c3c428f44ad35707164717eddb1f6a361177fd3eae84a4e18eb2329accde067d893e19c6069aba52815b5
d64cd46fc9f91f09ffc23823dc857de512b17275627f6d7db6e8847f6bbc34bc54acbd717bd508bbd6506b4d08274473
fe47b1fb8d9beb6e8b9e19596bb446e2587bb19e47b351ace8c2b7d5e27571b1bf8ec32e5ebfb29f4ed425f0f923b16d
5d56f7dbf6fedcc3de82d5b50d2b5b2be2b37dba9b1d77bc60d574f997e82fffbf8a1df03b5803d761a76be5eb6dac86
1b11ff069c7f6bbc59ec8c339eebeb7afc7fd2d5abcd6f7dfe40acbc19675fadf61989815affd4f57bb0afe795afff23
234f855e32f60e4d323686b2c69d758f44baa319e36e7ceac75a6c1ccb3323cf84d718edd8d78aba8ee422eefccea6d9
9174286d74843ac41e18eb75c4bd1fefe4ce485ad4742c5f779182ddac712bdf1ae942fdc7c371615f1a591ab1f26dbf
df138ceab2eadbae5b653eb825e2d8fa616f8e361b6ba36b8de9d1e9621f1fb7ae36e075db7d9ba8ce84e7bedade7fab
fb70753fee357f21601d5fad7327fe80f5dd97fa7f0bbbe037b18fb7eafe0dd43bf67e4e3d5b3c607341a9b6497c424e
17d5b9dda725bcfcabf53dd0f5ee55ffb556f7dbeaff08be835ee7dde934710dfe27f41c3f429bf9665a23aec18fe759
e21aec14ee14d75c9770baa09f4133b89bbab98ddac435e72eea12d7c0139410e3767105deba065ffa2af4e574396fa1
2d3c8fe6896be0d82f8826ae5f8b6bdb31791d3be671fd3b96ff3dd9abcd6ffe55bc9cefe6f5bc9013229e9ff36a5ecc
29676cc56eb5b8bce6acb695e20ab4750d3a21af3f17f64909afebaf2909aff140632bd00bf4882be059fe405cd1b6ae
69a785ddafcf48d8c753c77db9feed464e63075fff9f4f27d2b3b42fdd4b57520fed4577d265b49926d022f19df10c5a
41675017b553528c2fa46e9a4b1967bc0058052c13dfdc66693180faa5b8fc063621e1f5fd6313dd4c33690d4da125e2
bbf256cc8b89eff3f37d1be65a2d26bfc356db42c03abeed4fedfdfcaf0336011bc437bd695a0f58af3f29bfe1f5eb53
12dbbeff2d1cfb21ad20b783d12b9195c848d876bf7156414e635081684f1a4907d208da8ff6a0a914a671348a269209
066811f7ffed4bbbd3e1d44807887bd1ea693c6a768a63df950e116d2c4d136d344d16ad45de6be6d7f601260313e41d
5aead8af9f2cd1eadc775538f6c36112d324a648b43af76f951f4f53d03ac8305d41a5768dc10deb6724300c18034481
dd80467167753345805d8106602c603d33301a30e59dd4f5401360f7f6fff7b51f25d124315a62dbfdd3e5c74d0a2abd
ff79ac824aed831dcd3e68d118d2b07fea2442125109fb39e18884fddce0b6e799828d230a8a9f7f2a6f0f8aa80f0c0d
8d210cf527a440d50b08173d8f1ccc1ef24158434363c0e0f7e3af1f126cbe868646f510f4479f410d8dc15cff7abe9e
afe7ebf903737ced5ffbd7fe3fccfe4beb097ae90d86b7b33de4331ef8eb1f3a7e1d7f2dc7bf4d47b094ce60d8e7fb03
f6d02becebfc90e2dfa8707e507b9d4ffc7e88f88cfdbf7f2c1fffc07fffa3f35fdbf96f117779d877b68c52ee0fa857
c6ea1d3611974e61299d43d3e7fe83a8f4dfd2cff98687de625fe70f53e26faa30fe0625fe960afd372af1573a3fa87d
a44ffe9b7cc6bbfae4df0fbbf9e4df0fa37dc67e18e3937fbff1589ffcfbdf7fd552d5bbac48ea0f4e54f4325b5dfa8d
ad2e0d43554751d5cb6ca9f0fec3a8bca774b287ff093e63556fb352ff6364fc533ce64f517a15aa5e67a5fefdf43dfd
e0a7efe9873d95fc4fa830ffaa5e66a5d85bc9ff840af3afea6d568a4395fcb756987f55afb33ff75f57f7fedfacd03f
bccfd1ebb49f4bc9f733a42e61d2a5a7e9c602a997e8d65b74c36fbc8fd44b5ce4a153a9ea6eaa76556fb2521c2af517
97387a9d85f1dbba9c390fffaa5e65a550754b631efa9d5e6355efb2523c29f3bfc1d1eb2c8c7f85927f357fab64fe73
fdccff7a99bfa4c7eb53f53655a87a9b9562abcc7f5a893bed3cef54987f1583fd9927a21e7ec4d2d194cf0376534e3c
bd693fb17a8af54c2efa3656f425256ea6fc73c0090f7b82b6e93296b28fe3b4d0946c77f41a0bfb0ea9b7e8a561693f
87dc5f4c457c4b5dc7cfc8f8ddfa9c39b77fe5f55bcf4817f857ec7ee356f91cb1577c31a55711e75ca0f89fe41ede2c
9e6396f9e7c2fcafe27cfe131ef3d7c8e780bdec09a557b10ef35325f29ef4d0db54613f87dc5ff4223e77be335c98ff
a1fe4c32d1e3c6b996be5b5d4ea82eac0a6585724342aad4cce2bc0e90a39a112ed40fb896e342072211b1f5786c5d9a
7c8f3ce615db3ce64f0c2d11da92b62a4e2a94d759b4c7420fc850f47bdc7a7261451747b1fb8da7d62d33e60a1dcf7c
fc42cbcfe53f666b99464aeb27085da03276e7ff3decadd1bcee8fa30aa4f43197566649ff1eba407dc593468ff186d0
f793f93764fea5ddd6fef0c24aa90392300af3eee45f362fd8fa9adbf4fc7205e372da21db03bd88372363cf483d90da
d2ff78d89885f7dacb9c15677a462423eaddaee79f87168bf7a25ad776bf9e52422748e8620a7dcec27ab775418bea50
e2b0f052a3d3d8a6b73917598895aa6f8ff945ba9a15daa7a3fe63787d4283b744bddb3a409eb0b53b231ef51ecd959d
6feb7ee58cd2f51eb4befdebff7dd438f26fe4f3bf02e7df5dcfab65357ad5b7ad1394f3a8773f5d4e557773476affe4
5cf55e8bda3ff9fa3fd5bc6b78d67c249231179b39f399ba3566d252988ce4f501db778a99961ea8d09eb434191bf2ba
8cf67876a8d34c0dcf99c8b250684c47d3a650a8340af531bd706bb84be8832e3532797d482351a8d3a9ea67aa08e70a
f4448b7a9ff9cd23ce3497356685b6a9f03f22917ffd323ea1cbe98a57ed638d31b34091b3315730f6d3e5f4d3c71c68
bc6a6e35df34b3e6663323f2676971265d765b87d36bbc09bf9f32734eab548b53d5dbdcd118eafa9efefa9f4f452761
edbb33dc2d74de67f21ab106daebe5ec503adae1d2bf77f6e3d27e6b5d57d4d2035f2a34fbac7d43a222fdf98db451e8
df27c3c9aae8df9bd8c1b6ba74addb84d69ff77aac8e170aedbe6dbad6956af5d97ad695ead66f2fd4bafe7dad83e848
e3a1ba2dc63da16e6349d4aaffb602fdfb5bb94be8fd2f0dcbfae644417d5e14ba487c664e8692fdd2bfefa8ebb03443
aba67f7f95b11cbc9772ea5fad5fbffa0e5abf29896ae5bfd6f5ef75fd5fc717500f1fc52f8a6bf0f7d3524e92751d38
23aec14ea247c535f00e4ee5ff0e17c50bae61afa1359ca6b4a377e9686fbaaf779719b7f04271dc36cccfff9dafb872
7d3ceefc0dab5276556fb352ace34dbc81d3bc1ef125e5756777b3b538bd3439d31283f5fa6fafb8029e75343bd55eeb
720e75fdcfdbe9647a9f8ea50de2bbfd9be8715a4b59e7ef36ee4ff717e87dc6956f9a27d362eaa094a3c7a9da6d1d4f
2ffb725a4fab317f258e9f70fdbd46bba97a9bc5dfff56a6b7a9e203c0d2b3b4b537d55ed5bb1c6a50753bb58e67ede9
7f8ea143294a7b8b7bd16c2d4f5bc3733c60e95d4ef0f80bcab60ea8ddab4dd5eb2cfefbc913c5f16dcd4eb557f536b7
3754ddcec1aae33950fa9f1a435dff73a450fe8c0acdcf66a1f6d920743e478b7bc7eb85b66793f877a9666b77da9a9c
6aefa7cba9ea6aee689d4dad77a951ebfa9fb6eea7adf769eb7cda7a9de57a5597b3529d4eadb7a9a1517dfd4f55ef53
d5eff41a6bbd4e0d8da1a3ffe9a70fa815d334346a47ff539f210d0dadffa9fd6bffdabff6ff617bfd3a7e1dbf8e7ffb
e97f862bd423e480d71faa3d3f14d03ef8afffe8fcd776fe4beb11f655cf301cf0fb07ae505f717bfb0ff9c46f0cb0ff
6acfaf0b98ffa08804b407fffb8fc1f23ff8bfff33051a65df207b1b6165aca23ea03da28c55ff86cffca0882af19b3b
d8bf11d01e14c37cf25f3fc0f96ff0190f341a7df23fd4e1a7ffeba71feba78feb373fa87e6c5004d51f0e6a0faa5f1b
147efab77ef0d3c7f5fffbebc1f47383dfffd952d3777d12cda3b914a3596816be247b1b93957187326e927da7ecdb14
7bab3256b13f9ae5bfddc3ee373fa8fd78c41f73f96ff3f97d156d3e633fb42bfd8ec6c532ff9d1ef9f51b772a7da598
2b5bb5304fe6bf5661d5ff65aefa6f51ec337dea5baddfd60afd4f82ff8e0aead5afbe2b9d7fb47c4fb7f7b19edbb673
fd7694a8a91d892b94fa8f5558df41ebb7d6ebaffaf5bf85ba2947377be85f9f21f58f131efad30f50563c99db5ffde9
c9f2d9dd6ae95f2f87ff64095d6a55af3a51469f3a19e0f9cb5420f5eae0a875fd6bfdfc6f0fbde8d2dfbf50d17b9fa4
e8fbabf53753ea04e4fa59bf0b656d79d5af5f7d27cad4665fb00eaf3f5542673ed9477df9b453298313bdb2fe731ef5
aeeb7ba8d7ffdba2fea7c9bc3faad4bb5ddf318ff9edb252bcec318fbab771add4fd887bd4bb5f7d2703adbe39da24eb
dfebef490cf6faee6bfddb4dd77badd5ffa5742caaf3707c0eeb149fe7e78acfb2adcef5c08eb2d7b45ae467e256e5f3
77abebf372b9f9e7e1f8edcae7e9f682cfc703fbe9f81b88b7537ebeed149f65e7d6d4e73ffbf3b7fe1c5eab9fffcfa7
5390fb43f0beef10d7f33b0bea7982ac46affa3e01f636e5fa585b413d97bf32361bfe3a5cd7c13afb7d25b9bfd79fe7
16f4b5867912ba126ab5fe2ded9f66da95c68aef9e6dad1ff7f7d7e5c6a384f64f8bd39a2afc06d8d6fa195ba56f80b5
ee8f466debff0c43fd3752841ac4bd66f5ca1d5b618c0d791f5a297b83bc63aba19f776e354a981a1a1a55b8ffaf4e28
7fb1d0fc328a9aade5e5a5e9a575bb343406b7fe97adfb65eb7bb97badeba5a131f4f5bf543d20ad8ca2a1517bfa5ffa
8c686868fd2f1dbf8e5fc7afe3d7e75fe75fe77f28e77f60f593065abf29acfd57357ffacab0d67f1bcce0415ebf035d
ffbabeb5fedf50d6bfabb6fe5cb551ebfa77fafbffc2bc47b6737d05addf81f61fa9b17af7aa7f5df7b55aff79edc306
0fbd466380f52beb2bd48bdcde68a892eee487058d35ac7da961ddffdb28defbf5fdd49b3502ead5d657a9eeddf5df50
c3f9d7cf5ee8fa2f57ff7ee3a0f55bedfad3ef7f8ddaaeffa8f8cc1bf6f9fc1d2ef3f93912e8f3a7fee4a9a151bdcfff
85f5aff67ef5adeb57436330d77fa8e03b6c56bed3d6cffe69680ce5efff434ecdb3ae770d8d9a7bfed77e0e50df0dad
a1519bcfffea33a1a1a19fffd2d0f9d7d0f9d7f16b68e8f7bfae3f0d0d5dffba7e35346aaffe757d6b68d44efdeb7ad7
d0a8bdfad775afa1519bf5af6b5f43a356eb5f57bf8686fefcafa1a1517bf59f7ffe47f7bad77d2df675a2597fffd76a
7aacc77a5c4be361188d001b0ca72835e2ff76c2ff368019ea85d697b66bbbb60f65fb48fcc618a70fd1cef8cddd9d9e
e9df30e3234e1fa65198d9e4f47abe9eafe70fe6f97b62e68198fb09cc3e145cf171da850e0663ec477bd0541ce76338
d24138d6be38dae1e090bd69379a042639809a693a8efb511cf9df71ec4fe2e887815bf6a25de91030ccfe3496a6c1cf
38789a085fe3e16d0a38671f1a4d93c13c13a8855ab57fed5ffbafaaff23f00acec26b3811afe2e2a2711d1d8957740e
5ed3c9785597168d43f469bcc2afe0359e84577949d1384a9fc52bfe2a5ef32978d597178d993e8508be8c18fe0351fc
57d138424721a27311d31711d56545e3307d06119e8d18bf802867178d0d3a1a119f8798bf84a83b8ac63a7e1d7f6dc7
3f1f113f89986f47d4af22eeeb10f9b388fd4144ff2e78e9fbf4397a0aecf41b3a9fde0247dd48a7d24b60aac7e80ada
8af3f11d9c913fe19cdc81b3f23acecb0d38332fe0dc3c8cb3f33e78ecc7741cfd0d6cf65bfa3abd034ebb854ea757c0
6c4fd01ceac5f9fa16ced81f70ce7e85b3f61acedbf53873cfe3dc3d84b3f71e78ef87f479fa2bd8ef5eba80de0607de
44a7d1cb60c2c7e94aeac1f9fc1ecee85f704eefc2597d13e77501ceec2a9cdb477176b78027afa1e3e9ef60cb07e822
da08cebc8dcea4b560ce65348fb238dfdfc419ff3dcef92f71d6ff89f3fe139cf9e770eeff1b67ffffc0ab3fa063e869
b0eb3df435fa1738f617f49ff4bf60daffa16fd007c8c77791913f232777222b6f202f3f43665e446e1e4176368387af
a619b4026c7c3f5d48dde0e45be90cea02332fa5b99441bebe8d8cfd1139fb35b2b60e79fb2932f70fe4ee77c8de26f0
f68fe8587a06ec7d1fcda20de0f09b6926ad01932fa14e4a239f5721a3cb91d3bb91d5f5c8ebcf91d9d5c8ed62643705
9ebf964ea09560fb45d44e4970fe426aa304983f4e31cae9fcd77cfe89e7d37c3e828ee027e949de93f6e4dbe9763e8b
cee257e955f6b30fa361fc7dfa3e7f8e3ec74fd153fc09fa04ff867ec3e7d3f9fc16bde56bafa33afe0e7d878fa423f9
4ff427fe387d9cefa03bf81c3a875fa7d77ded236804ff987eccc7d171fc37fa1bef47fbf16fe9b7fc75fa3abf43eff8
da4314e26fd1b7f8d3f469fe03fd813f461fe35fd1aff82bf4157e8d5ef3b50fa7e1fc43fa217f9e3ecf7fa5bff2beb4
2fdf4bf7f2057401bf4d6ffbdaa314e5efd1f7f8b3f459fe0bfd85f7a6bdf92eba8bbf4a5fe537e94d5f7b2335f23574
0d1f4fc7f3dfe9ef7c001dc00fd0037c115dc41b69a3af9d89f99bf44dfe147d8a7f4fbfe78fd247f997f44bfe327d99
ff49fff4b5ef443bf10fe8077c0c1dc34fd3d3fc49fa24df43f7f0d7e86bfc2ffa97af3d4211fe2e7d978fa2a3f8cff4
67de8bf6e23be94e3e97cee537e80d5f7b0335f0d57435cfa019bc8256f0feb43fdf4ff7f38574217753b7af3d4c61fe
367d9b3f439fe13fd21f791c8de35fd3aff96c3a9bd7d13a5f7b3dd5f38fe8477c2c1dcbcfd0333c9ec6f37d741fcfa2
59bc8136f8da0d32f82aba8a8fa6a379392de77d681fbe9beee6f3e83c5e4feb7ded26997c2d5dcb27d009bc9256f204
9ac08b6811b7533b2729e96bb76f00448da3ca459da3d245ada3da45bda3e245cda3ea45dda3f245eda3fa5fe5915831
46f248be0eebc6757c1d9f88d5e3443e919fc51af22c3fcb07622539900fe407b19e3cc80ff2c558552ee68bf95dac2d
eff2bb163f802104478025044f80290457802d045f803104678035046f80390477803ddee2315891c6f018be11ebd28d
7c239f8ad5e9543e955fc21af512bfc48762a53a940fe5c7b05e3dc68ff11558b5aee02b782bd6aeadbcd5e217308ce0
18b08ce019308de01ab08de01b308ee01cb08ee01d308fe01eb0cfebbc0b56bc5d7817be01ebde0d7c039f8cd5ef643e
995fc01af802bfc00763253c980fe687b11e3ecc0ff3a558152fe54bf97dac8deff3fb163f81a1044781a5044f81a904
5781ad045f81b1046781b5046f81b9047781bddee13db0a2eec17bf02d58576fe15bf874acaea7f3e9fc0ad6d857f815
9e8a95762a4fe527b0de3ec14ff01cacba73780ef762edede55e8bdfc07082e3c07282e7c07482ebc07682efc07882f3
c07a82f7c07c82fbc07eaff1ce58b177e69df97aacdbd7f3f57c1256ef93f8247e1e6bf8f3fc3c1f8495fc203e881fc2
7afe103fc4976055bf842fe1f7b0b6bfc7ef59fc0886141c0996143c09a6145c09b6147c09c6149c09d614bc09e614dc
09f67c9b77c78e6077de9d6fc2bee026be894fc3eee0343e8d5fc61ee1657e990fc74ee1703e9c1fc77ee1717e9cafc4
aee14abe927bb077e8e11e8b5fc1b08263c1b28267c1b4826bc1b6826fc1b88273c1ba8277c1bc827bc1be6ff26ed871
ecc6bbf102ec3b16f0023e05bb8f53f8145e853dc82a5ec593b01399c493f851ec471ee547f972ec4a2ee7cb790bf626
5b788bc5cf6068c1d16069c1d3606ac1d5606bc1d7606cc1d9606dc1db606ec1dd60ef8ddc8c1d4d3337f36dd8d7dcc6
b7f199d8dd9cc967f25aec71d6f25a9e8e9dce749ececbb0df59c6cb781e763df3781e67b1f7c972b6480050f080e402
870f242738bc20b9c142d0f9823f2487383c22b9c4e113c9290eaf486eb11074bee01fc9410e0f492e72f8487292c34b
929b2c049d2ff84b7298c36392cb1c3e939ce6f09ae4360b41e70bfe931ce8f0a0e442870f25273abc28b9d142d0f982
3f25873a3c2ab9d4e153c9a90eaf4a6eb51074bee05fc9c10e0f4b2e76f85872b2c3cb929b2d049d2ff85b72b8c3e392
cb1d3e979ceef0bae4760b41e793faa3dc20e8d4b352d745f5add47951bd2b756f43ec2fdce042887d871b5c08b11f71
830b21f6296e70211cfe5078a4884f145e29e21785678af846e11d1b627fe4061742ec9bdce04288fd941b5c08b1cf72
830be1f097c263457ca6f05a11bf293c57c4770aefd910fb3b37b81062dfe7061742ec07dde042887da21b5c08873f15
1e2de25385578bf855e1d922be5578d786d89fbac18510fb5637b810623feb061742ec73dde04290df8fcf0dc445fce0
c3172aaaedbf887f7cf8c8979f7cf84a45b5fd17f19f0f1ffaf2a30f5faaa8b6ff22fef5e1635f7ef6e16b15d5f64f41
7f023e80e05bbf01ebdb0f45fb974ac1c150b43faa141c0cbefc13909f02f357407ef343d1feb152703014ed4f2b0507
0355fbe7c3f000740dc71f98ffaacc9f8151e3f153adffd4f803a081f75f831d5cdbf87fa60a77f9
""")))


def _tables():
    bits = [()]
    sums = [0]
    digits = [None] * 512
    for i in range(9):
        bits += [t + (i,) for t in bits]
        sums += [s + i + 1 for s in sums]
        digits[1 << i] = bytes((49 + i,))

    # Index by 46 * run length + sum. The low bit represents digit 1.
    meta = [None] * 460
    sets = [[] for _ in range(460)]
    for m in range(3, 512):
        sets[46 * m.bit_count() + sums[m]].append(m)
    for i in range(184, 460):
        combos = sets[i]
        if combos:
            # Index directly by the surviving subset of digit sets (at most 12 bits).
            cache = [None] * (1 << len(combos))
            union = 0
            must = 511
            for mask in combos:
                union |= mask
                must &= mask
            cache[-1] = union, must
            meta[i] = union, (next(_ROWS), cache, combos), False

    # Zero rows also cover impossible residual sums after fixing a digit.
    pairs = [(0,) * 512] * 46
    for s in range(3, 18):
        img = pairs[s] = next(_ROWS)
        meta[92 + s] = img[511], img, True
    for s in range(6, 25):
        triples = []
        union = 0
        for i in range(9):
            bit = 1 << i
            img = pairs[s - i - 1]
            # Exclude both the fixed digit and its partner from the pair.
            clear = 511 ^ (bit | img[bit])
            triples.append((bit, img, clear))
            union |= img[511] & clear
        meta[138 + s] = union, triples, True
    return meta, bits, digits


META, BITS, DIGB = _tables()
SINGLE = list(map(bool, DIGB))
LOOKUP = [META[i::46] for i in range(46)]


def _search(dom, ctx, queue=None, BITS=BITS, single=SINGLE, count=list(map(len, BITS))):
    # Only the domains need copying when branching. The queues are scratch
    # space and can be reused once the caller has finished propagation.
    targets, run_cells, run_combos, run_other, short, long, cell_a, cell_d = ctx
    M = len(targets)
    if queue is None:
        in_queue = [True] * M
    else:
        in_queue = [False] * M
        short.clear()
        long[:] = (None,)
        for rid in queue:
            in_queue[rid] = True
            targets[rid].append(rid)
    # A sentinel drains the short queue first. New entries are visited
    # by these same list iterators, with short runs taking priority.
    for rid in long:
        if rid is not None:
            in_queue[rid] = False
            cells = run_cells[rid]
            others = run_other[rid]

            # A candidate must meet every cell domain and contain no missing
            # digits. Compute singleton and unique-digit information in that pass.
            support, cache, combos = run_combos[rid]
            valid = -1
            seen = multi = singles = 0
            for ci in cells:
                d = dom[ci]
                valid &= support[d]
                if single[d]:
                    if singles & d:
                        return None
                    singles |= d
                else:
                    multi |= seen & d
                    seen |= d
            if not seen:
                if not valid:
                    return None
                continue
            valid &= ~support[511 ^ (seen | singles)]
            if not valid:
                return None
            info = cache[valid]
            if info is None:
                union = 0
                must = 511
                x = valid
                while x:
                    low = x & -x
                    combo = combos[low.bit_length() - 1]
                    union |= combo
                    must &= combo
                    x ^= low
                cache[valid] = union, must
            else:
                union, must = info
            allowed = union ^ singles
            unique = must & seen & ~(multi | singles)
            if unique or seen & ~allowed:
                for ci in cells:
                    d = dom[ci]
                    if not single[d]:
                        nd = d & unique
                        if nd:
                            if not single[nd]:
                                return None
                        else:
                            nd = d & allowed
                            if not nd:
                                return None
                        if nd != d:
                            dom[ci] = nd
                            other = others[ci]
                            if not in_queue[other]:
                                in_queue[other] = True
                                targets[other].append(other)
                # When all remaining digits have unique positions, each
                # was just placed. No second visit is needed for this run.
                if allowed != unique:
                    in_queue[rid] = True
                    long.append(rid)
        for rid in short:
            in_queue[rid] = False
            cells = run_cells[rid]
            others = run_other[rid]
            c0 = cells[0]
            c1 = cells[1]
            d0 = dom[c0]
            d1 = dom[c1]
            if len(cells) == 2:
                img = run_combos[rid]
                nd0 = d0 & img[d1]
                if not nd0:
                    return None
                nd1 = d1 & img[nd0]
            else:
                c2 = cells[2]
                d2 = dom[c2]
                triples = run_combos[rid]
                # Fix one digit. Each possible second digit has exactly
                # one partner, and the same map takes the partner back.
                if count[d0] < count[d2]:
                    d0, d2, c0, c2 = d2, d0, c2, c0
                if count[d1] < count[d2]:
                    d1, d2, c1, c2 = d2, d1, c2, c1
                nd0 = nd1 = nd2 = 0
                for index in BITS[d2]:
                    bit, img, clear = triples[index]
                    x = img[d1] & d0 & clear
                    if x:
                        nd0 |= x
                        nd1 |= img[x]
                        nd2 |= bit
                if not nd2:
                    return None
                if nd2 != d2:
                    dom[c2] = nd2
                    other = others[c2]
                    if not in_queue[other]:
                        in_queue[other] = True
                        targets[other].append(other)
            if nd0 != d0:
                dom[c0] = nd0
                other = others[c0]
                if not in_queue[other]:
                    in_queue[other] = True
                    targets[other].append(other)
            if nd1 != d1:
                dom[c1] = nd1
                other = others[c1]
                if not in_queue[other]:
                    in_queue[other] = True
                    targets[other].append(other)
        short.clear()

    # Minimum remaining values. Two is the smallest possible branch.
    best = -1
    best_n = 10
    for i in range(len(dom)):
        d = dom[i]
        if not single[d]:
            n = count[d]
            if n < best_n:
                best = i
                best_n = n
                if n == 2:
                    break
    if best < 0:
        return dom
    d = dom[best]
    r0 = cell_a[best]
    r1 = cell_d[best]
    while d:
        bit = d & -d
        d ^= bit
        ndom = dom[:]
        ndom[best] = bit
        result = _search(ndom, ctx, (r0, r1))
        if result:
            return result
    return None


def solve_block(block):
    tokens = block.split()
    C = block.count(32, 0, block.find(10)) + 1
    L = len(tokens)
    # A nonblank ends the last run and a final dot terminates index().
    tokens.extend((None, b'.'))
    cell_a = []
    cell_d = []
    run_cells = []
    run_tables = []
    # Each run references the opposite cell-to-run map, indexed by blank ID.
    run_other = []
    down = [0] * C
    cget = CLUE_CACHE.get
    tindex = tokens.index
    DOT = b'.'
    ci = nr = 0
    idx = tindex(DOT)
    while idx < L:
        tok = tokens[idx - 1]
        info = cget(tok)
        if info is None:
            info = _clue(tok)
        ra = nr
        nr += 1
        ac = []
        run_cells.append(ac)
        run_tables.append(info[1])
        run_other.append(cell_d)
        while tokens[idx] == DOT:
            tok = tokens[idx - C]
            c = idx % C
            if tok == DOT:
                rd = down[c]
                run_cells[rd].append(ci)
            else:
                info = cget(tok)
                if info is None:
                    info = _clue(tok)
                down[c] = rd = nr
                nr += 1
                run_cells.append([ci])
                run_tables.append(info[0])
                run_other.append(cell_a)
            ac.append(ci)
            cell_a.append(ra)
            cell_d.append(rd)
            ci += 1
            idx += 1
        idx = tindex(DOT, idx + 1)

    run_combos = [None] * nr
    run_unions = [0] * nr
    targets = [None] * nr
    short = []
    long = [None]
    for rid in range(nr):
        union, table, is_short = run_tables[rid][len(run_cells[rid])]
        run_unions[rid] = union
        run_combos[rid] = table
        targets[rid] = target = short if is_short else long
        target.append(rid)

    dom = [run_unions[a] & run_unions[d]
           for a, d in zip(cell_a, cell_d)]

    ctx = (targets, run_cells, run_combos, run_other, short, long, cell_a, cell_d)
    solved_dom = _search(dom, ctx)
    return block.replace(b'.', b'%b') % tuple(map(DIGB.__getitem__, solved_dom))


def solve_batch(raw):
    if b'\r' in raw:
        raw = raw.replace(b'\r\n', b'\n')
    out_blocks = []
    for block in raw.split(b'\n\n'):
        block = block.rstrip(b'\n')
        if not block:
            continue
        out_blocks.append(solve_block(block))
    return b'\n\n'.join(out_blocks) + b'\n'


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(input_dir)
    raw = open(input_dir + '/' + name, 'rb').read()
    result = solve_batch(raw)
    open(output_dir + '/' + name[:-3] + '.out', 'wb').write(result)


if __name__ == '__main__':
    main()
