const features = [
    { title: "AI Content Generator", description: "Generate high-quality marketing content for social media, blogs, ads, and more in seconds." },
    { title: "Smart Analytics", description: "Get AI-powered insights into your marketing performance and optimize your campaigns automatically." },
    { title: "Multi-Platform Automation", description: "Schedule and publish content across all your marketing channels with intelligent automation." },
    { title: "Team Collaboration", description: "Work together seamlessly with advanced team management and collaboration features." },
    { title: "API Integration", description: "Connect Luanch Local with your existing tools using our powerful REST API and webhooks." },
    { title: "24/7 Support", description: "Get help when you need it with our dedicated support team and comprehensive documentation." }
];

const FeatureCard = ({ title, description }) => (
    <div className="bg-[var(--glass)] border border-[var(--glass-border)] rounded-2xl p-6 backdrop-blur-xl hover:translate-y-[-10px] hover:border-[rgba(0,245,255,0.5)] hover:shadow-2xl transition-all duration-300">
        <h3 className="text-xl font-bold text-[var(--primary)] mb-3">{title}</h3>
        <p className="text-gray-300">{description}</p>
    </div>
);

const Features = () => {
    return (
        <section className="py-20 px-4">
            <div className="max-w-7xl mx-auto">
                <h2 className="text-4xl sm:text-5xl font-black text-center mb-12 gradient-text">
                    Powerful AI Marketing Tools
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                    {features.map((feature, index) => (
                        <FeatureCard key={index} title={feature.title} description={feature.description} />
                    ))}
                </div>
            </div>
        </section>
    );
};

export default Features;
