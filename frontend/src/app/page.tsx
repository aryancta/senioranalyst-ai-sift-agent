'use client'

import { Hero } from '@/components/landing/Hero'
import { FeatureCards } from '@/components/landing/FeatureCards'
import { HowItWorks } from '@/components/landing/HowItWorks'
import { DemoCasesSection } from '@/components/landing/DemoCasesSection'

export default function HomePage() {
  return (
    <div className="min-h-screen">
      <Hero />
      <FeatureCards />
      <HowItWorks />
      <DemoCasesSection />
      
      {/* Footer */}
      <footer className="border-t bg-muted/30 py-12">
        <div className="container mx-auto px-4 text-center">
          <div className="mb-8">
            <h3 className="text-lg font-semibold text-gradient mb-2">
              SeniorAnalyst-AI
            </h3>
            <p className="text-muted-foreground">
              Autonomous incident response at the speed of AI-accelerated attacks
            </p>
          </div>
          
          <div className="flex flex-col md:flex-row justify-center items-center space-y-4 md:space-y-0 md:space-x-8 text-sm text-muted-foreground">
            <div>
              Built for hackathon by <span className="text-primary">Aryan Choudhary</span>
            </div>
            <div>
              Contact: <a href="mailto:aryancta@gmail.com" className="text-primary hover:underline">
                aryancta@gmail.com
              </a>
            </div>
            <div>
              <a href="https://github.com/aryanchoudhary/senioranalyst-ai" className="text-primary hover:underline">
                GitHub Repository
              </a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}