import { useQuery } from "@tanstack/react-query"
import { MessageCircle } from "lucide-react"
import { whatsappApi } from "@/api/misc"

export function WhatsAppFloatingButton() {
  const { data, isError } = useQuery({
    queryKey: ["whatsapp", "support-link"],
    queryFn: whatsappApi.supportLink,
    retry: false,
    staleTime: 10 * 60 * 1000,
  })

  // Store hasn't set a WhatsApp number yet — hide entirely rather than
  // show a broken/dead button.
  if (isError || !data?.link) return null

  return (
    <a
      href={data.link}
      target="_blank"
      rel="noopener noreferrer"
      className="fixed bottom-5 right-5 z-50 flex size-14 items-center justify-center rounded-full bg-jade text-white shadow-lg shadow-jade/30 transition-transform hover:scale-105"
      aria-label="Chat with us on WhatsApp"
    >
      <MessageCircle size={26} />
    </a>
  )
}
