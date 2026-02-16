"use client"

import Link from "next/link"
import { Button } from "@/components/ui/button"
import {
  MessageSquare,
  Bot,
  Users,
  BarChart3,
  Clock,
  CheckCircle,
  ArrowRight,
  Zap,
  Shield,
  Globe,
} from "lucide-react"

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <nav className="flex items-center justify-between border-b px-6 py-4">
        <Link href="/" className="flex items-center space-x-2">
          <div className="h-8 w-8 rounded-lg bg-primary flex items-center justify-center">
            <MessageSquare className="h-5 w-5 text-primary-foreground" />
          </div>
          <span className="text-xl font-bold">AgentWave</span>
        </Link>
        <div className="flex items-center gap-4">
          <Link href="/login">
            <Button variant="ghost">Sign In</Button>
          </Link>
          <Link href="/register">
            <Button>Get Started</Button>
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="px-6 py-24 md:py-32">
        <div className="mx-auto max-w-5xl text-center">
          <div className="inline-flex items-center rounded-full bg-primary/10 px-4 py-2 text-sm font-medium text-primary mb-6">
            <Zap className="mr-2 h-4 w-4" />
            Powered by Claude AI
          </div>
          <h1 className="text-4xl font-bold tracking-tight sm:text-6xl mb-6">
            AI-Powered Customer Service
            <span className="block text-primary">That Never Sleeps</span>
          </h1>
          <p className="mx-auto max-w-2xl text-lg text-muted-foreground mb-8">
            Deploy intelligent WhatsApp agents that handle customer inquiries 24/7.
            Your team monitors, intervenes when needed, and closes more deals.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link href="/login">
              <Button size="lg" className="w-full sm:w-auto">
                Start Free Trial
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
            <Button size="lg" variant="outline" className="w-full sm:w-auto">
              Watch Demo
            </Button>
          </div>
          <p className="mt-4 text-sm text-muted-foreground">
            No credit card required • 14-day free trial
          </p>
        </div>
      </section>

      {/* Social Proof */}
      <section className="border-y bg-muted/30 px-6 py-12">
        <div className="mx-auto max-w-5xl text-center">
          <p className="text-sm text-muted-foreground mb-8">Trusted by 500+ businesses worldwide</p>
          <div className="flex flex-wrap items-center justify-center gap-8 md:gap-16 opacity-50">
            {["Shopify", "Stripe", "Notion", "Slack", "Vercel"].map((company) => (
              <span key={company} className="text-xl font-bold">
                {company}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="px-6 py-24">
        <div className="mx-auto max-w-6xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold tracking-tight sm:text-4xl mb-4">
              Everything You Need to Scale Customer Support
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Automate responses, maintain control, and deliver exceptional customer experiences at any scale.
            </p>
          </div>

          <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
            {[
              {
                icon: Bot,
                title: "AI-Powered Responses",
                description: "Claude AI understands context and provides accurate, helpful responses to customer queries.",
              },
              {
                icon: MessageSquare,
                title: "WhatsApp Native",
                description: "Meet customers where they are. Seamless integration with WhatsApp Business API.",
              },
              {
                icon: Users,
                title: "Human Handoff",
                description: "AI handles routine queries. Your team steps in when complex issues arise.",
              },
              {
                icon: Clock,
                title: "24/7 Availability",
                description: "Never miss a customer inquiry. AI responds instantly, day or night.",
              },
              {
                icon: BarChart3,
                title: "Real-Time Dashboard",
                description: "Monitor all conversations, track metrics, and gain insights in one place.",
              },
              {
                icon: Globe,
                title: "Multi-Language",
                description: "Support customers in their preferred language with AI translation.",
              },
            ].map((feature, index) => (
              <div key={index} className="rounded-lg border bg-card p-6">
                <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center mb-4">
                  <feature.icon className="h-6 w-6 text-primary" />
                </div>
                <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
                <p className="text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-muted/30 px-6 py-24">
        <div className="mx-auto max-w-5xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold tracking-tight sm:text-4xl mb-4">
              Up and Running in Minutes
            </h2>
            <p className="text-lg text-muted-foreground">
              Three simple steps to transform your customer service.
            </p>
          </div>

          <div className="grid gap-8 md:grid-cols-3">
            {[
              {
                step: "01",
                title: "Connect WhatsApp",
                description: "Link your WhatsApp Business account in just a few clicks.",
              },
              {
                step: "02",
                title: "Train Your AI",
                description: "Add products, FAQs, and knowledge base. AI learns your business.",
              },
              {
                step: "03",
                title: "Go Live",
                description: "Start automating. Monitor conversations and intervene when needed.",
              },
            ].map((step) => (
              <div key={step.step} className="text-center">
                <div className="text-6xl font-bold text-primary/20 mb-4">{step.step}</div>
                <h3 className="text-xl font-semibold mb-2">{step.title}</h3>
                <p className="text-muted-foreground">{step.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Stats */}
      <section className="px-6 py-24">
        <div className="mx-auto max-w-5xl">
          <div className="grid gap-8 md:grid-cols-4 text-center">
            {[
              { value: "87%", label: "AI Resolution Rate" },
              { value: "2.3s", label: "Avg Response Time" },
              { value: "24/7", label: "Availability" },
              { value: "500+", label: "Happy Customers" },
            ].map((stat) => (
              <div key={stat.label}>
                <div className="text-4xl font-bold text-primary mb-2">{stat.value}</div>
                <div className="text-muted-foreground">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section className="bg-muted/30 px-6 py-24">
        <div className="mx-auto max-w-5xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold tracking-tight sm:text-4xl mb-4">
              Simple, Transparent Pricing
            </h2>
            <p className="text-lg text-muted-foreground">
              Start free. Scale as you grow.
            </p>
          </div>

          <div className="grid gap-8 md:grid-cols-3">
            {[
              {
                name: "Starter",
                price: "$49",
                description: "Perfect for small businesses.",
                features: [
                  "1 WhatsApp number",
                  "Up to 1,000 conversations/month",
                  "Basic AI responses",
                  "Email support",
                ],
              },
              {
                name: "Pro",
                price: "$149",
                description: "For growing teams.",
                features: [
                  "3 WhatsApp numbers",
                  "Up to 5,000 conversations/month",
                  "Advanced AI with RAG",
                  "Real-time dashboard",
                  "Priority support",
                ],
                popular: true,
              },
              {
                name: "Enterprise",
                price: "Custom",
                description: "For large organizations.",
                features: [
                  "Unlimited numbers",
                  "Unlimited conversations",
                  "Custom AI training",
                  "Dedicated account manager",
                  "SLA guarantee",
                ],
              },
            ].map((plan) => (
              <div
                key={plan.name}
                className={`rounded-lg border bg-card p-8 ${
                  plan.popular ? "border-primary shadow-lg scale-105" : ""
                }`}
              >
                {plan.popular && (
                  <div className="inline-flex items-center rounded-full bg-primary px-3 py-1 text-xs font-medium text-primary-foreground mb-4">
                    Most Popular
                  </div>
                )}
                <h3 className="text-xl font-semibold mb-2">{plan.name}</h3>
                <div className="flex items-baseline gap-1 mb-2">
                  <span className="text-4xl font-bold">{plan.price}</span>
                  {plan.price !== "Custom" && <span className="text-muted-foreground">/month</span>}
                </div>
                <p className="text-muted-foreground mb-6">{plan.description}</p>
                <ul className="space-y-3 mb-8">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-center gap-2">
                      <CheckCircle className="h-5 w-5 text-primary flex-shrink-0" />
                      <span className="text-sm">{feature}</span>
                    </li>
                  ))}
                </ul>
                <Button className="w-full" variant={plan.popular ? "default" : "outline"}>
                  {plan.price === "Custom" ? "Contact Sales" : "Get Started"}
                </Button>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="px-6 py-24">
        <div className="mx-auto max-w-3xl text-center">
          <h2 className="text-3xl font-bold tracking-tight sm:text-4xl mb-4">
            Ready to Transform Your Customer Service?
          </h2>
          <p className="text-lg text-muted-foreground mb-8">
            Join hundreds of businesses using AgentWave to deliver exceptional customer experiences.
          </p>
          <Link href="/login">
            <Button size="lg">
              Start Your Free Trial
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </Link>
          <p className="mt-4 text-sm text-muted-foreground">
            14-day free trial • No credit card required
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t px-6 py-12">
        <div className="mx-auto max-w-6xl">
          <div className="grid gap-8 md:grid-cols-4">
            <div>
              <Link href="/" className="flex items-center space-x-2 mb-4">
                <div className="h-8 w-8 rounded-lg bg-primary flex items-center justify-center">
                  <MessageSquare className="h-5 w-5 text-primary-foreground" />
                </div>
                <span className="text-xl font-bold">AgentWave</span>
              </Link>
              <p className="text-sm text-muted-foreground">
                AI-powered customer service for WhatsApp.
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Product</h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li><Link href="/features" className="hover:text-foreground">Features</Link></li>
                <li><Link href="/pricing" className="hover:text-foreground">Pricing</Link></li>
                <li><Link href="/integrations" className="hover:text-foreground">Integrations</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Company</h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li><Link href="/about" className="hover:text-foreground">About</Link></li>
                <li><Link href="/blog" className="hover:text-foreground">Blog</Link></li>
                <li><Link href="/careers" className="hover:text-foreground">Careers</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Legal</h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li><Link href="/privacy" className="hover:text-foreground">Privacy</Link></li>
                <li><Link href="/terms" className="hover:text-foreground">Terms</Link></li>
                <li><Link href="/security" className="hover:text-foreground">Security</Link></li>
              </ul>
            </div>
          </div>
          <div className="mt-12 border-t pt-8 text-center text-sm text-muted-foreground">
            <p>&copy; {new Date().getFullYear()} AgentWave. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
