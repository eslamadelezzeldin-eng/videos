"""Picks an illustrative 3D icon for every idea from its English on-screen text."""
import re
RULES = [
    (r"think big|momentum|quick", "FaRocket"), (r"think of people", "FaUsers"), (r"think continually|always", "FaRedo"), (r"think bottom|bottom line|improving|10%|4,500|10,000", "FaChartLine"),
    (r"without lines|boundar", "FaDoorOpen"), (r"ownership|own", "FaKey"), (r"act on|apply|action|active|passive", "FaBolt"), (r"define", "FaSearch"),
    (r"spreads", "FaFire"), (r"strength|gifts|skills|confidence|track record|respect", "FaMedal"), (r"expectation|know what|you need|job requires|position", "FaClipboardCheck"),
    (r"support", "FaHandsHelping"), (r"roles|special", "FaUserTie"), (r"important|where they stand|stand", "FaBullseye"),
    (r"hard decision|decision|principle|can't have it all", "FaBalanceScale"), (r"give up|continue|quit|hard-won", "FaMountain"),
    (r"intern|graduate|learnable|learning", "FaGraduationCap"), (r"invest", "FaCoins"), (r"receive|give|job", "FaHandsHelping"),
    (r"monitor", "FaEye"), (r"motivat", "FaFire"), (r"varied|experience", "FaRoute"), (r"idoliz", "FaUserShield"), (r"thank", "FaHeart"),
    (r"trust|handshake", "FaHandshake"), (r"integrity|words and actions", "FaBalanceScale"), (r"time|hour|deadline|late", "FaClock"),
    (r"vision|see it|never see|look ahead", "FaBinoculars"), (r"look within|heart|care", "FaHeart"), (r"look behind|history|past", "FaHistory"),
    (r"look around", "FaGlobeAfrica"), (r"look above|values|faith", "FaStar"), (r"look beside|resources|tools", "FaToolbox"),
    (r"problem|solve|puzzle", "FaPuzzlePiece"), (r"identify|collect|data|search|spot|radar", "FaSearch"), (r"implement|process", "FaCogs"),
    (r"rules|evaluate|checklist", "FaClipboardCheck"), (r"change|routine|new way|digital", "FaSyncAlt"), (r"fear|failure|unknown|insecur", "FaExclamationTriangle"),
    (r"purpose|goal|target|focus", "FaBullseye"), (r"reward|benefit|salary|pay|value|money|budget|investment|cost", "FaCoins"),
    (r"attitude|mood|happen|feel|negative", "FaSmile"), (r"think|idea|learnable|skill|learn", "FaLightbulb"),
    (r"communicat|listen|confront|talk|speak|voice", "FaComments"), (r"question|ask", "FaQuestionCircle"),
    (r"encourag|hope|believe|worthwhile", "FaHeart"), (r"success|win|great|best|good vs", "FaTrophy"),
    (r"discipline|start|commitment|effort", "FaDumbbell"), (r"hir|candidate|select|player|recruit|choose", "FaUserPlus"),
    (r"mentor|coach|train|model|equip|teach", "FaChalkboardTeacher"), (r"secur|safe|protect|credib", "FaShieldAlt"),
    (r"consisten|steady", "FaAnchor"), (r"character|personhood|integr", "FaGem"), (r"momentum|quick|big things|think big", "FaRocket"),
    (r"responsib", "FaUserCheck"), (r"climate|thermo", "FaThermometerHalf"), (r"successor|reproduc|generation|multiply|legacy", "FaSitemap"),
    (r"delegat|load|share", "FaShareSquare"), (r"control|lock", "FaLock"), (r"grow|develop|nurtur|seed|potential", "FaSeedling"),
    (r"priorit|organize|top 3|tasks|80|20%", "FaTasks"), (r"influence|follow", "FaBullhorn"), (r"level|position|permission|production", "FaLayerGroup"),
    (r"people|team|member|dream|together|leaders", "FaUsers"), (r"standard|result|bottom line|production", "FaChartLine"),
    (r"reputation|image|title", "FaUserTie"), (r"bench|seat", "FaChair"), (r"price", "FaFire"), (r"plan|path", "FaRoute"),
    (r"egypt|mena", "FaMapMarkerAlt"),
]
def pick(text, fallback="FaLightbulb"):
    t = text.lower()
    for pat, ic in RULES:
        if re.search(pat, t): return ic
    return fallback
