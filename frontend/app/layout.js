import './globals.css';
import { Noto_Sans_Lao } from "next/font/google";

const notoSansLao = Noto_Sans_Lao({
  subsets: ["lao"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-lao",
});
export const metadata = {
  title: 'LVB Bank AI Assistant',
  description: 'Trợ lý AI nội bộ RAG của LVB — chạy local',
};

export const viewport = { width: 'device-width', initialScale: 1 };

// Đặt theme/ngôn ngữ trước khi vẽ để không bị nháy sáng-tối
const init = `try{var p=JSON.parse(localStorage.getItem('lvb.prefs')||'{}');var d=document.documentElement;d.dataset.theme=p.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');if(p.lang)d.lang=p.lang}catch(e){}`;

export default function RootLayout({ children }) {
  return (
    <html lang="lo" className={notoSansLao.variable} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: init }} />
      </head>
      <body className ={notoSansLao.className}>{children}</body>
    </html>
  );
}
