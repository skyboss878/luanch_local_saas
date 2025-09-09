import Hero from '../components/Hero';
import Features from '../components/Features';

const LandingPage = ({ onLoginClick }) => {
  return (
    <>
      <Hero onLoginClick={onLoginClick} />
      <Features />
    </>
  );
};

export default LandingPage;
